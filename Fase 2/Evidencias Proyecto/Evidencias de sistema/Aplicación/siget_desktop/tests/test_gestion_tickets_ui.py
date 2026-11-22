"""Atención, asignación y transiciones de tickets desde el escritorio."""
import unittest
from unittest.mock import patch

from PySide6.QtWidgets import QApplication

from siget_desktop.api import services
from siget_desktop.auth.session import current_session
from siget_desktop.tests.qt_helpers import limpiar_widgets
from siget_desktop.ui.dialogs.gestion_ticket_dialog import GestionarTicketDialog
from siget_desktop.ui.dialogs.tickets_dialogs import DetalleTicketDialog, MensajesEnviadosTicketDialog
from siget_desktop.ui.views.tickets_view import TicketsView

APP = QApplication.instance() or QApplication([])
MODULO = "siget_desktop.ui.dialogs.gestion_ticket_dialog"
ESTADOS = [{"id_estado_ticket": n, "nombre": nombre} for n, nombre in enumerate(["Abierto", "En Proceso", "En Espera", "Resuelto", "Cerrado"], 1)]


class GestionTicketsUiTests(unittest.TestCase):
    def setUp(self):
        current_session.clear()
        current_session.set_tokens("token-pruebas", 3600)
        self.perfil()
        self.worker = patch(f"{MODULO}.ApiWorker").start()
        self.addCleanup(patch.stopall)

    def tearDown(self):
        current_session.clear()
        limpiar_widgets()

    def perfil(self, rol="Técnico de soporte", permisos=None):
        current_session.update_user_info({"id_usuario": 2, "roles": [rol], "permisos": permisos if permisos is not None else ["TICKET_ATENDER"], "acceso_escritorio": True})

    def dialogo(self, estado="Abierto", responsable=None):
        dialogo = GestionarTicketDialog(1)
        dialogo._on_datos({"ticket": {"id_ticket": 1, "codigo_ticket": "TCK-0001", "asunto": "Soporte", "estado": {"nombre": estado}, "id_tecnico_asignado": responsable}, "estados": ESTADOS, "usuarios": [{"id_usuario": 3, "nombres": "Técnico", "apellidos": "Disponible", "activo": True, "roles": ["Técnico de soporte"]}]})
        self.worker.reset_mock()
        return dialogo

    def test_tomar_requiere_confirmacion_y_no_duplica_envio_mientras_espera(self):
        dialogo = self.dialogo()
        self.assertTrue(dialogo.btn_tomar.isEnabled())
        self.assertTrue(dialogo.panel_asignacion.isHidden())
        self.assertFalse(dialogo.btn_atencion.isEnabled())
        with patch(f"{MODULO}.confirmar_operacion", return_value=False) as confirmar:
            dialogo._tomar()
            self.worker.assert_not_called()
            confirmar.return_value = True
            dialogo._tomar()
            self.worker.assert_called_once_with(services.tomar_ticket, id_ticket=1)
            dialogo._tomar()
            self.assertEqual(self.worker.call_count, 1)
            self.assertFalse(dialogo.btn_tomar.isEnabled())

    def test_responsable_puede_atender_y_cambiar_solo_a_estados_permitidos(self):
        dialogo = self.dialogo("En Proceso", 2)
        self.assertTrue(dialogo.btn_atencion.isEnabled())
        self.assertEqual({dialogo.combo_estado.itemText(n) for n in range(dialogo.combo_estado.count())}, {"En Espera", "Resuelto"})
        with patch(f"{MODULO}.confirmar_operacion", return_value=True):
            dialogo._registrar_atencion()
            self.worker.assert_not_called()
            dialogo.input_mensaje.setPlainText("Se revisó la conexión.")
            dialogo._registrar_atencion()
            self.worker.assert_called_once_with(services.registrar_atencion_ticket, id_ticket=1, mensaje="Se revisó la conexión.")
        dialogo._on_error(RuntimeError("Sin conexión"))
        self.assertTrue(dialogo.btn_atencion.isEnabled())
        self.assertIn("Sin conexión", dialogo.lbl_mensaje.text())

    def test_cambio_de_estado_se_envia_con_id_del_catalogo_y_motivo(self):
        dialogo = self.dialogo("Abierto", 2)
        dialogo.combo_estado.setCurrentText("En Proceso")
        dialogo.input_motivo_estado.setText("Comienza el diagnóstico.")
        with patch(f"{MODULO}.confirmar_operacion", return_value=True):
            dialogo._cambiar_estado()
        self.worker.assert_called_once_with(services.cambiar_estado_ticket, id_ticket=1, id_estado_ticket=2, mensaje="Comienza el diagnóstico.")

    def test_guardar_nota_conserva_el_cambio_de_estado_preparado(self):
        dialogo = self.dialogo("En Proceso", 2)
        self.assertEqual(dialogo.combo_estado.currentIndex(), -1)
        dialogo.combo_estado.setCurrentText("Resuelto")
        dialogo.input_motivo_estado.setText("Equipo operativo.")
        dialogo.input_mensaje.setPlainText("Pruebas realizadas.")
        with patch(f"{MODULO}.confirmar_operacion", return_value=True) as confirmar:
            dialogo._registrar_atencion()
            self.worker.assert_called_once_with(services.registrar_atencion_ticket, id_ticket=1, mensaje="Pruebas realizadas.")
            self.assertEqual(confirmar.call_args.args[1], "Enviar mensaje al solicitante")
            self.assertIn("Pruebas realizadas.", confirmar.call_args.args[2])
            dialogo._on_operacion({}, campo=dialogo.input_mensaje)
            self.assertIn("Ver mis mensajes enviados", dialogo.lbl_mensaje.text())
            dialogo._on_datos({"ticket": dialogo._ticket, "estados": ESTADOS})
            self.assertEqual(dialogo.input_mensaje.toPlainText(), "")
            self.assertEqual(dialogo.input_motivo_estado.text(), "Equipo operativo.")
            self.assertEqual(dialogo.combo_estado.currentText(), "Resuelto")
            dialogo._cambiar_estado()
            self.worker.assert_called_with(services.cambiar_estado_ticket, id_ticket=1, id_estado_ticket=4, mensaje="Equipo operativo.")

    def test_aviso_de_validacion_desaparece_al_editar_su_campo(self):
        dialogo = self.dialogo("En Proceso", 2)
        dialogo._registrar_atencion()
        self.assertFalse(dialogo.lbl_mensaje.isHidden())
        dialogo.input_motivo_estado.setText("Texto para otra acción.")
        self.assertFalse(dialogo.lbl_mensaje.isHidden())
        dialogo.input_mensaje.setPlainText("Se revisó el equipo.")
        self.assertTrue(dialogo.lbl_mensaje.isHidden())

    def test_resuelto_solo_ofrece_cierre_y_cerrado_no_admite_escritura(self):
        dialogo = self.dialogo("Resuelto", 2)
        self.assertFalse(dialogo.btn_atencion.isEnabled())
        self.assertEqual(dialogo.combo_estado.itemText(0), "Cerrado")
        self.assertFalse(dialogo.btn_estado.isEnabled())
        dialogo.combo_estado.setCurrentText("Cerrado")
        self.assertTrue(dialogo.btn_estado.isEnabled())
        cerrado = self.dialogo("Cerrado", 2)
        self.assertFalse(cerrado.btn_estado.isEnabled())
        self.assertFalse(cerrado.btn_atencion.isEnabled())
        self.assertTrue(cerrado.btn_tomar.isHidden())

    def test_historial_accesible_en_ticket_cerrado_y_en_detalle(self):
        dialogo = self.dialogo("Cerrado", 2)
        self.assertTrue(dialogo.btn_mensajes.isEnabled())
        self.assertTrue(dialogo.panel_nota.isHidden())
        with patch(f"{MODULO}.MensajesEnviadosTicketDialog") as historial:
            dialogo.btn_mensajes.click()
            historial.assert_called_once_with(1, "TCK-0001", dialogo)
        with patch("siget_desktop.ui.dialogs.tickets_dialogs.ApiWorker"):
            detalle = DetalleTicketDialog(1)
            self.assertFalse(detalle.btn_mensajes.isEnabled())
            detalle._on_datos({"codigo_ticket": "TCK-0001"})
            self.assertTrue(detalle.btn_mensajes.isEnabled())
            with patch("siget_desktop.ui.dialogs.tickets_dialogs.MensajesEnviadosTicketDialog") as historial:
                detalle.btn_mensajes.click()
                historial.assert_called_once_with(1, "TCK-0001", detalle)

    def test_historial_muestra_mensajes_como_texto_de_solo_lectura(self):
        with patch("siget_desktop.ui.dialogs.tickets_dialogs.ApiWorker") as worker:
            historial = MensajesEnviadosTicketDialog(1, "TCK-0001")
            worker.assert_called_once_with(services.listar_atenciones_propias, id_ticket=1)
            historial._on_datos([])
            self.assertIn("Todavía no has enviado mensajes", historial.mensajes.toPlainText())
            historial._on_datos([{"fecha_registro": "2026-11-03T15:00:00-03:00", "mensaje": "<b>Texto enviado</b>"}])
            self.assertTrue(historial.mensajes.isReadOnly())
            self.assertIn("<b>Texto enviado</b>", historial.mensajes.toPlainText())

    def test_otro_tecnico_no_puede_atender_ni_reasignar(self):
        dialogo = self.dialogo("En Proceso", 3)
        self.assertFalse(dialogo.btn_atencion.isEnabled())
        self.assertFalse(dialogo.btn_estado.isEnabled())
        self.assertTrue(dialogo.panel_asignacion.isHidden())
        dialogo._registrar_atencion()
        dialogo._asignar()
        self.worker.assert_not_called()

    def test_admin_solo_asigna_y_exige_motivo(self):
        self.perfil("Administrador del sistema", ["TICKET_ASIGNAR"])
        dialogo = self.dialogo()
        self.assertTrue(dialogo.panel_atencion.isHidden())
        self.assertFalse(dialogo.panel_asignacion.isHidden())
        with patch(f"{MODULO}.confirmar_operacion", return_value=True):
            dialogo._asignar()
            self.worker.assert_not_called()
            dialogo.input_motivo_asignacion.setText("Asignación por especialidad.")
            dialogo._asignar()
        self.worker.assert_called_once_with(services.asignar_ticket, id_ticket=1, id_tecnico_asignado=3, motivo="Asignación por especialidad.")

    def test_sin_permiso_no_aparecen_acciones_y_admin_no_ve_atender(self):
        self.perfil(permisos=[])
        vista = TicketsView()
        self.assertTrue(vista.btn_atender.isHidden())
        self.assertTrue(vista.btn_asignar.isHidden())
        self.perfil("Administrador del sistema", ["TICKET_ASIGNAR"])
        vista.actualizar_permisos_ui()
        self.assertTrue(vista.btn_atender.isHidden())
        self.assertFalse(vista.btn_asignar.isHidden())

    def test_al_guardar_recarga_y_al_cerrar_sesion_descarta_respuestas(self):
        dialogo = self.dialogo("Abierto", 2)
        with patch.object(dialogo, "_cargar_datos") as cargar:
            dialogo._on_operacion({})
            self.assertTrue(dialogo.hubo_cambios)
            cargar.assert_called_once()
        dialogo._cargar_datos()
        callback = self.worker.return_value.signals.finished.connect.call_args.args[0]
        current_session.clear()
        callback({"ticket": {"asunto": "Respuesta tardía"}})
        self.assertNotIn("Respuesta tardía", dialogo.lbl_titulo.text())

    def test_boton_atender_abre_la_gestion_del_ticket_y_actualiza_el_listado(self):
        vista = TicketsView()
        vista._on_datos_cargados([{"id_ticket": 1, "estado": {"nombre": "Abierto"}, "id_tecnico_asignado": None}])
        vista.tabla.selectRow(0)
        with patch("siget_desktop.ui.views.tickets_view.GestionarTicketDialog") as dialogo, patch.object(vista, "cargar_tickets") as cargar, patch("siget_desktop.ui.views.tickets_view.notificar_cambio") as notificar:
            dialogo.return_value.hubo_cambios = True
            vista.btn_atender.click()
            dialogo.assert_called_once_with(1, vista)
            dialogo.return_value.exec.assert_called_once()
            cargar.assert_called_once()
            notificar.assert_called_once_with(vista)

    def test_servicios_utilizan_los_contratos_existentes_sin_acceder_a_postgres(self):
        with patch("siget_desktop.api.services.api_client") as cliente:
            cliente.post.return_value = cliente.patch.return_value = {"id_ticket": 1}
            services.tomar_ticket(1)
            cliente.post.assert_called_with("/api2/tickets/1/tomar/", json={})
            cliente.get.return_value = []
            self.assertEqual(services.listar_atenciones_propias(1), [])
            cliente.get.assert_called_with("/api2/tickets/1/atenciones/")
            services.registrar_atencion_ticket(1, "Detalle")
            cliente.post.assert_called_with("/api2/tickets/1/atenciones/", json={"mensaje": "Detalle"})
            services.cambiar_estado_ticket(1, 2, "Motivo")
            cliente.patch.assert_called_with("/api2/tickets/1/estado/", json={"id_estado_ticket": 2, "mensaje": "Motivo"})
            services.asignar_ticket(1, 3, "Especialidad")
            cliente.post.assert_called_with("/api2/tickets/1/asignar/", json={"id_tecnico_asignado": 3, "motivo": "Especialidad"})
