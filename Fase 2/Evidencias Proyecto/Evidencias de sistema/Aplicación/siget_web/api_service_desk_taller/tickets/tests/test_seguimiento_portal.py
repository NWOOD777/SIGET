from unittest.mock import Mock, patch

from django.test import SimpleTestCase
from django.urls import reverse


class SeguimientoPortalTests(SimpleTestCase):
    def test_volver_al_inicio_con_y_sin_filtro(self):
        seguimiento = reverse("tickets_web:seguimiento")
        inicio = reverse("inicio")
        usuario = Mock()

        for codigo in ("", "TCK-9999"):
            with (
                self.subTest(codigo=codigo),
                patch("api_service_desk_taller.tickets.web_views._solicitante_actual", return_value=usuario),
                patch("api_service_desk_taller.tickets.web_views.identidad_portal", return_value={}),
                patch("api_service_desk_taller.tickets.web_views.Ticket.objects.filter") as filtrar,
            ):
                consulta = filtrar.return_value.select_related.return_value
                if codigo:
                    consulta.order_by.return_value.filter.return_value = []
                else:
                    consulta.order_by.return_value = []

                respuesta = self.client.get(seguimiento, {"codigo": codigo} if codigo else {})

                self.assertEqual(respuesta.status_code, 200)
                self.assertTemplateUsed(respuesta, "tickets/seguimiento.html")
                self.assertEqual(respuesta.context["codigo"], codigo)
                self.assertInHTML(
                    f'<a class="tracking-button tracking-button-secondary" href="{inicio}">← Volver al inicio</a>',
                    respuesta.content.decode(),
                )
