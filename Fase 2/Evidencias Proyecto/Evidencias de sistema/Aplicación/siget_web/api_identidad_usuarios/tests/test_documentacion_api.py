"""Documentación de desarrollo y esquemas separados de las APIs propias."""
import json
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from functools import lru_cache
from importlib import import_module, reload

from django.conf import settings
from django.test import Client, SimpleTestCase, override_settings
from django.urls import NoReverseMatch, URLResolver, clear_url_caches, get_resolver, resolve, reverse
from drf_spectacular.validation import validate_schema
from rest_framework.views import APIView

METODOS = {"get", "post", "put", "patch", "delete"}


@lru_cache(maxsize=3)
def esquema(numero):
    respuesta = Client().get(
        reverse(f"api{numero}-schema"),
        HTTP_ACCEPT="application/vnd.oai.openapi+json",
    )
    if respuesta.status_code != 200:
        raise AssertionError(f"El esquema {numero} respondió {respuesta.status_code}.")
    return json.loads(respuesta.content)


@contextmanager
def rutas_documentacion(debug):
    urls = import_module(settings.ROOT_URLCONF)
    try:
        with override_settings(DEBUG=debug):
            reload(urls)
            clear_url_caches()
            esquema.cache_clear()
            yield
    finally:
        reload(urls)
        clear_url_caches()
        esquema.cache_clear()


def operaciones(resolver, prefijo=""):
    for entrada in resolver.url_patterns:
        ruta = prefijo + str(entrada.pattern)
        if isinstance(entrada, URLResolver):
            yield from operaciones(entrada, ruta)
        else:
            clase = getattr(entrada.callback, "cls", None)
            if clase and issubclass(clase, APIView) and "/schema/" not in ruta and "/docs/" not in ruta:
                permitidos = entrada.callback.initkwargs.get("http_method_names", clase.http_method_names)
                for metodo in METODOS.intersection(permitidos):
                    if hasattr(clase, metodo):
                        yield ruta.split("/", 1)[0], metodo


class DocumentacionAPITests(SimpleTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.enterClassContext(rutas_documentacion(True))

    def test_documentacion_no_se_publica_fuera_de_desarrollo(self):
        rutas = ("/api1/activos/", "/api2/tickets/", "/api3/usuarios/me/")
        vistas = {ruta: resolve(ruta).func for ruta in rutas}
        with rutas_documentacion(False):
            for numero in (1, 2, 3):
                for tipo in ("docs", "schema"):
                    with self.subTest(api=numero, tipo=tipo):
                        respuesta = self.client.get(f"/api{numero}/{tipo}/")
                        self.assertEqual(respuesta.status_code, 404)
                        with self.assertRaises(NoReverseMatch):
                            reverse(f"api{numero}-{tipo}")
            for ruta, vista in vistas.items():
                self.assertIs(resolve(ruta).func, vista)

    def test_docs_publicas_enlazan_su_esquema_y_recursos_locales(self):
        for numero in (1, 2, 3):
            with self.subTest(api=numero):
                respuesta = self.client.get(reverse(f"api{numero}-docs"))
                self.assertEqual(respuesta.status_code, 200)
                self.assertContains(respuesta, reverse(f"api{numero}-schema"))
                self.assertContains(respuesta, "drf_spectacular_sidecar/swagger-ui-dist/swagger-ui-bundle.js")
                self.assertNotContains(respuesta, "cdn.jsdelivr.net")

    def test_esquemas_son_validos_y_aislan_los_endpoints(self):
        for numero, cantidad in ((1, 24), (2, 33), (3, 11)):
            with self.subTest(api=numero):
                datos = esquema(numero)
                validate_schema(datos)
                self.assertTrue(datos["info"]["title"].startswith(f"API {numero}"))
                self.assertEqual(len(datos["paths"]), cantidad)
                self.assertTrue(all(p.startswith(f"/api{numero}/") for p in datos["paths"]))
                self.assertFalse(any("/docs/" in p or "/schema/" in p for p in datos["paths"]))

    def test_todos_los_metodos_de_negocio_estan_documentados(self):
        actuales = list(operaciones(get_resolver()))
        for numero in (1, 2, 3):
            esperados = sum(1 for prefijo, _ in actuales if prefijo == f"api{numero}")
            publicados = sum(
                1 for ruta in esquema(numero)["paths"].values()
                for metodo in ruta if metodo in METODOS
            )
            self.assertEqual(publicados, esperados)

    def test_entradas_reutilizan_los_serializadores_de_negocio(self):
        casos = (
            (1, "/api1/activos/", "post", "numero_serie"),
            (2, "/api2/tickets/", "post", "asunto"),
            (2, "/api2/ordenes-trabajo/", "post", "id_ticket"),
            (3, "/api3/usuarios/aprovisionar/", "post", "correo"),
        )
        for numero, ruta, metodo, campo in casos:
            with self.subTest(ruta=ruta):
                datos = esquema(numero)
                cuerpo = datos["paths"][ruta][metodo]["requestBody"]["content"]["application/json"]["schema"]
                nombre = cuerpo["$ref"].rsplit("/", 1)[-1]
                self.assertIn(campo, datos["components"]["schemas"][nombre]["properties"])

    def test_autenticacion_bearer_y_sesion_usan_los_esquemas_de_siget(self):
        for numero in (1, 2, 3):
            seguridad = esquema(numero)["components"]["securitySchemes"]
            self.assertEqual(seguridad["BearerAuth"]["scheme"], "bearer")
            self.assertEqual(seguridad["SessionAuth"]["in"], "cookie")
            self.assertEqual(seguridad["SessionAuth"]["name"], "sessionid")

        requisitos = esquema(1)["paths"]["/api1/activos/identificar/"]["get"]["security"]
        self.assertEqual(requisitos, [{"BearerAuth": []}, {"SessionAuth": []}])

    def test_esquemas_concurrentes_conservan_su_identidad(self):
        def consultar(numero):
            respuesta = Client().get(
                reverse(f"api{numero}-schema"),
                HTTP_ACCEPT="application/vnd.oai.openapi+json",
            )
            return numero, respuesta.status_code, json.loads(respuesta.content)

        with ThreadPoolExecutor(max_workers=3) as pool:
            resultados = list(pool.map(consultar, (1, 2, 3, 3, 2, 1)))
        for numero, estado, datos in resultados:
            self.assertEqual(estado, 200)
            self.assertTrue(datos["info"]["title"].startswith(f"API {numero}"))
            self.assertTrue(all(p.startswith(f"/api{numero}/") for p in datos["paths"]))
