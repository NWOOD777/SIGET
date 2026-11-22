"""
Pruebas de enrutamiento y resolución de URLs para el módulo de usuarios,
administración RBAC y Django admin en SIGET.
"""

from django.test import SimpleTestCase
from django.urls import Resolver404, resolve, reverse


class UrlsRoutingTests(SimpleTestCase):
    """
    Verificación de la estructura de enrutamiento:

    - Autenticación externa: /auth/...
    - Administración RBAC: /administracion/...
    - Django Admin técnico: /admin/...
    """

    def test_01_reverse_auth_login(self):
        self.assertEqual(
            reverse("usuarios:auth_login"),
            "/auth/login/",
        )

    def test_02_reverse_auth_callback(self):
        self.assertEqual(
            reverse("usuarios:auth_callback"),
            "/auth/callback/",
        )

    def test_03_reverse_auth_logout(self):
        self.assertEqual(
            reverse("usuarios:auth_logout"),
            "/auth/logout/",
        )

    def test_04_reverse_auth_recover(self):
        self.assertEqual(
            reverse("usuarios:auth_recover"),
            "/auth/recover/",
        )

    def test_05_rutas_administrativas_web_ya_no_existen(self):
        rutas_removidas = [
            "/administracion/usuarios/",
            "/administracion/usuarios/1/",
            "/administracion/usuarios/1/roles/",
            "/administracion/roles/2/permisos/",
        ]
        for ruta in rutas_removidas:
            with self.subTest(ruta=ruta):
                with self.assertRaises(Resolver404):
                    resolve(ruta)

    def test_09_admin_sigue_resolviendo_django_admin(self):
        match = resolve("/admin/")

        self.assertEqual(
            match.app_name,
            "admin",
        )

    def test_10_auth_admin_ya_no_es_ruta_valida_siget(self):
        with self.assertRaises(
            Resolver404
        ):
            resolve("/auth/admin/")

    def test_11_portal_no_expone_rutas_de_administracion_de_soporte(self):
        """
        Valida que las rutas web operativas de soporte (/soporte/, /soporte/activos/)
        no se exponen en el portal de autoservicio. Las operaciones administrativas
        se realizan desde el cliente de escritorio mediante las APIs.
        """
        rutas_soporte = [
            "/soporte/",
            "/soporte/activos/",
        ]
        for ruta in rutas_soporte:
            with self.subTest(ruta=ruta):
                with self.assertRaises(Resolver404):
                    resolve(ruta)


    def test_apis_resuelven_con_su_prefijo(self):
        rutas = (
            ("/api1/activos/", "api_activos_asignaciones"),
            ("/api1/solicitudes-asignacion/", "api_activos_asignaciones"),
            ("/api1/asignaciones/", "api_activos_asignaciones"),
            ("/api2/tickets/", "api_service_desk_taller"),
            ("/api2/ordenes-trabajo/", "api_service_desk_taller"),
            ("/api2/repuestos/", "api_service_desk_taller"),
            ("/api2/reportes/dashboard/", "api_service_desk_taller"),
            ("/api2/auditoria/", "api_service_desk_taller"),
            ("/api3/usuarios/me/", "api_identidad_usuarios"),
        )
        for ruta, paquete in rutas:
            with self.subTest(ruta=ruta):
                vista = resolve(ruta).func
                self.assertTrue(vista.cls.__module__.startswith(paquete + "."))

    def test_prefijos_no_exponen_recursos_de_otras_apis(self):
        for ruta in (
            "/api1/tickets/", "/api1/usuarios/", "/api2/activos/",
            "/api2/usuarios/", "/api3/activos/", "/api3/tickets/",
        ):
            with self.subTest(ruta=ruta), self.assertRaises(Resolver404):
                resolve(ruta)
