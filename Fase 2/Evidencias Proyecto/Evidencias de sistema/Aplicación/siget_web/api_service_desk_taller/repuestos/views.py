from django.db.models import F
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema, extend_schema_view
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from api_identidad_usuarios.permissions import PuedeAdministrarUsuarios
from api_identidad_usuarios.services import obtener_usuario_actual

from .models import Repuesto
from .permissions import PuedeConsultarCatalogoRepuestos
from .serializers import AjusteStockRepuestoSerializer, EstadoRepuestoSerializer, IngresoRepuestoSerializer, StockMinimoRepuestoSerializer
from .services import actualizar_stock_minimo_repuesto, ajustar_stock_repuesto, cambiar_estado_repuesto, registrar_ingreso_repuesto


@extend_schema_view(
    post=extend_schema(
        request=IngresoRepuestoSerializer,
        responses={201: OpenApiTypes.OBJECT},
    ),
)
class IngresoRepuestoView(APIView):
    permission_classes = [PuedeAdministrarUsuarios]

    def post(self, request):
        serializer = IngresoRepuestoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        assert isinstance(datos, dict)

        usuario = obtener_usuario_actual(request._request)
        assert usuario is not None

        resultado = registrar_ingreso_repuesto(
            datos,
            usuario,
        )

        return Response(
            {
                "mensaje": "Ingreso de repuestos registrado correctamente.",
                **resultado,
            },
            status=status.HTTP_201_CREATED,
        )


@extend_schema_view(
    get=extend_schema(
        responses={200: {"type": "array", "items": {"type": "object", "additionalProperties": {}}}},
        parameters=[
            OpenApiParameter('search', OpenApiTypes.STR, OpenApiParameter.QUERY),
            OpenApiParameter('estado', OpenApiTypes.STR, OpenApiParameter.QUERY),
        ],
    ),
)
class ListadoRepuestosView(APIView):
    permission_classes = [PuedeConsultarCatalogoRepuestos]

    def get(self, request):
        busqueda = request.query_params.get("search", "").strip()

        estado = request.query_params.get("estado", "activos").strip().lower()

        if estado not in ("activos", "inactivos", "todos"):
            from rest_framework.exceptions import ValidationError

            raise ValidationError({"estado": "Utilice activos, inactivos o todos."})

        repuestos = Repuesto.objects.all()

        if estado == "activos":
            repuestos = repuestos.filter(activo=True)
        elif estado == "inactivos":
            repuestos = repuestos.filter(activo=False)

        repuestos = repuestos.order_by("id_repuesto")

        if busqueda:
            from django.db.models import Q

            repuestos = repuestos.filter(Q(codigo_repuesto__icontains=busqueda) | Q(nombre__icontains=busqueda))

        resultado = [
            {
                "id_repuesto": r.id_repuesto,
                "codigo_repuesto": r.codigo_repuesto,
                "nombre": r.nombre,
                "marca_modelo": r.marca_modelo,
                "stock_actual": r.stock_actual,
                "stock_minimo": r.stock_minimo,
                "activo": r.activo,
                "estado_stock": ("Stock crítico" if r.stock_actual <= r.stock_minimo else "Normal"),
                "cantidad_sugerida": max(0, r.stock_minimo - r.stock_actual + 1),
                "precio_unitario": str(r.precio_unitario),
            }
            for r in repuestos
        ]

        return Response(resultado)


@extend_schema_view(
    get=extend_schema(
        responses={200: OpenApiTypes.OBJECT},
    ),
)
class AlertasRepuestosView(APIView):
    """Listado de repuestos con stock igual o inferior al mínimo."""

    permission_classes = [PuedeAdministrarUsuarios]

    def get(self, request):
        repuestos = Repuesto.objects.filter(activo=True, stock_actual__lte=F("stock_minimo")).order_by("stock_actual", "id_repuesto")

        alertas = []

        for repuesto in repuestos:
            cantidad_sugerida = max(
                0,
                repuesto.stock_minimo - repuesto.stock_actual + 1,
            )

            alertas.append(
                {
                    "id_repuesto": repuesto.id_repuesto,
                    "codigo_repuesto": repuesto.codigo_repuesto,
                    "nombre": repuesto.nombre,
                    "stock_actual": repuesto.stock_actual,
                    "stock_minimo": repuesto.stock_minimo,
                    "cantidad_sugerida": cantidad_sugerida,
                    "estado": "Stock Crítico",
                }
            )

        return Response(
            {
                "total_alertas": len(alertas),
                "estado_general": ("STOCK_CRITICO" if alertas else "NORMAL"),
                "alertas": alertas,
            }
        )


@extend_schema_view(
    patch=extend_schema(
        request=StockMinimoRepuestoSerializer,
        responses={200: OpenApiTypes.OBJECT},
        parameters=[
            OpenApiParameter('id_repuesto', OpenApiTypes.INT, OpenApiParameter.PATH),
        ],
    ),
)
class StockMinimoRepuestoView(APIView):
    permission_classes = [PuedeAdministrarUsuarios]

    def patch(self, request, id_repuesto):
        serializer = StockMinimoRepuestoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        assert isinstance(datos, dict)

        usuario = obtener_usuario_actual(request._request)
        assert usuario is not None

        resultado = actualizar_stock_minimo_repuesto(
            id_repuesto=id_repuesto,
            nuevo_minimo=datos["stock_minimo"],
            usuario=usuario,
        )

        return Response(
            {
                "mensaje": "Stock mínimo actualizado correctamente.",
                **resultado,
            }
        )


@extend_schema_view(
    patch=extend_schema(
        request=AjusteStockRepuestoSerializer,
        responses={200: OpenApiTypes.OBJECT},
        parameters=[
            OpenApiParameter('id_repuesto', OpenApiTypes.INT, OpenApiParameter.PATH),
        ],
    ),
)
class AjusteStockRepuestoView(APIView):
    permission_classes = [PuedeAdministrarUsuarios]

    def patch(self, request, id_repuesto):
        serializer = AjusteStockRepuestoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        assert isinstance(datos, dict)

        usuario = obtener_usuario_actual(request._request)
        assert usuario is not None

        resultado = ajustar_stock_repuesto(
            id_repuesto=id_repuesto,
            nuevo_stock=datos["nuevo_stock"],
            motivo=datos["motivo"],
            usuario=usuario,
        )

        return Response(
            {
                "mensaje": "Stock ajustado correctamente.",
                **resultado,
            }
        )


@extend_schema_view(
    patch=extend_schema(
        request=EstadoRepuestoSerializer,
        responses={200: OpenApiTypes.OBJECT},
        parameters=[
            OpenApiParameter('id_repuesto', OpenApiTypes.INT, OpenApiParameter.PATH),
        ],
    ),
)
class EstadoRepuestoView(APIView):
    permission_classes = [PuedeAdministrarUsuarios]

    def patch(self, request, id_repuesto):
        serializer = EstadoRepuestoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        datos = serializer.validated_data
        assert isinstance(datos, dict)

        usuario = obtener_usuario_actual(request._request)
        assert usuario is not None

        resultado = cambiar_estado_repuesto(
            id_repuesto=id_repuesto,
            activo=datos["activo"],
            motivo=datos["motivo"],
            usuario=usuario,
        )

        return Response(
            {
                "mensaje": ("Repuesto reactivado correctamente." if resultado["activo"] else "Repuesto dado de baja correctamente."),
                **resultado,
            }
        )
