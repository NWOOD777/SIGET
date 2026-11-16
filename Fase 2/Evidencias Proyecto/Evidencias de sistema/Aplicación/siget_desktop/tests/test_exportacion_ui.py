import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from openpyxl import load_workbook
from PySide6.QtCore import QDate, QStandardPaths
from PySide6.QtPdf import QPdfDocument
from PySide6.QtWidgets import QApplication, QFileDialog, QMessageBox

from siget_desktop.tests.qt_helpers import limpiar_widgets
from siget_desktop.ui.dialogs.qr_dialogs import EtiquetasQRDialog
from siget_desktop.ui.views.parque_ti_view import ParqueTIView
from siget_desktop.ui.views.reportes_view import ReportesView


class ExportacionUITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        temporal = TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        self.carpeta = Path(temporal.name)
        self.addCleanup(limpiar_widgets)
        self.enterContext(patch.object(ReportesView, "_tiene_permiso", return_value=True))
        self.enterContext(patch.object(ParqueTIView, "_tiene_permiso", return_value=True))
        self.enterContext(patch.object(ReportesView, "cargar_categorias"))
        self.enterContext(patch.object(ParqueTIView, "_iniciar_worker"))
        self.vista = ReportesView()
        self.addCleanup(self.vista.deleteLater)
        self.vista._datos_reportes = {}
        self.parque = self.vista.view_parque_ti
        self.parque._datos = {}
        self.parque._filtros_consultados = ("2026-10-01", "2026-11-02", "")

    def test_pdf_y_excel_conservan_fechas_chilenas(self):
        periodos = (
            (QDate(2026, 10, 1), QDate(2026, 11, 2), "01/10/2026", "02/11/2026", "01-10-2026_al_02-11-2026"),
            (QDate(2024, 2, 29), QDate(2024, 3, 1), "29/02/2024", "01/03/2024", "29-02-2024_al_01-03-2024"),
        )

        def elegir_archivo(_ventana, _titulo, ruta_propuesta, _filtro):
            return str(self.carpeta / Path(ruta_propuesta).name), ""

        for desde, hasta, inicio, fin, sufijo in periodos:
            with (
                self.subTest(periodo=sufijo),
                patch.object(QFileDialog, "getSaveFileName", side_effect=elegir_archivo) as guardar,
                patch.object(QMessageBox, "information"),
                patch.object(QMessageBox, "critical") as error,
            ):
                self.vista.fecha_inicio.setDate(desde)
                self.vista.fecha_fin.setDate(hasta)
                self.vista._datos_reportes = {}
                self.vista.exportar_pdf()
                self.vista.exportar_excel()

                pdf = self.carpeta / f"SIGET_Reporte_{sufijo}.pdf"
                excel = self.carpeta / f"SIGET_Reporte_{sufijo}.xlsx"
                self.assertEqual([Path(llamada.args[2]).name for llamada in guardar.call_args_list], [pdf.name, excel.name])
                error.assert_not_called()

                documento = QPdfDocument()
                try:
                    self.assertEqual(documento.load(str(pdf)), QPdfDocument.Error.None_)
                    self.assertIn(f"Período: {inicio} al {fin}", documento.getAllText(0).text())
                finally:
                    documento.close()

                libro = load_workbook(excel, read_only=True)
                try:
                    self.assertEqual(libro["Resumen"]["B2"].value, inicio)
                    self.assertEqual(libro["Resumen"]["B3"].value, fin)
                finally:
                    libro.close()

    def test_dialogos_proponen_documentos_o_carpeta_personal(self):
        home = self.carpeta / "home"
        documentos = home / "Documentos"
        documentos.mkdir(parents=True)
        archivo = home / "archivo.txt"
        archivo.touch()
        destinos = (
            (str(documentos), documentos),
            ("", home),
            (str(home / "inexistente"), home),
            (str(archivo), home),
        )
        self.enterContext(patch.object(EtiquetasQRDialog, "_permitido", return_value=True))
        self.enterContext(patch.object(EtiquetasQRDialog, "_generar"))
        etiquetas = EtiquetasQRDialog([1])
        self.addCleanup(etiquetas.deleteLater)
        etiquetas.etiquetas = [{"codigo_inventario": "ACT-0001"}]
        exportaciones = (
            self.vista.exportar_pdf,
            self.vista.exportar_excel,
            self.parque.exportar_pdf,
            self.parque.exportar_excel,
            etiquetas._guardar_pdf,
        )

        for ubicacion, esperado in destinos:
            with patch.object(QStandardPaths, "writableLocation", return_value=ubicacion), patch.object(Path, "home", return_value=home):
                for exportar in exportaciones:
                    with (
                        self.subTest(ubicacion=ubicacion, exportacion=exportar.__qualname__),
                        patch.object(QFileDialog, "getSaveFileName", return_value=("", "")) as guardar,
                    ):
                        exportar()
                        guardar.assert_called_once()
                        self.assertEqual(Path(guardar.call_args.args[2]).parent, esperado)
