from django_filters.rest_framework import DjangoFilterBackend
from drf_spectacular.utils import extend_schema

from rest_framework import status, generics, mixins, filters, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import MethodNotAllowed, PermissionDenied
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.exceptions import (
    APIException,
    ValidationError,
)

from django.shortcuts import get_object_or_404

from booking.exceptions import ConflictException
from booking.filters import ServiceOfferingFilter
from booking.models import (
    ServiceOffering,
    ProviderProfile,
    AvailabilitySlot,
    Reservation
)
from booking.pagination import ServiceOfferingPagination
from booking.permissions import IsProviderOrReadOnly
from booking.serializers import (
    ServiceOfferingSerializer,
    ServiceDetailSerializer,
    ProviderProfileSerializer,
    ProviderDetailSerializer,
    AvailabilitySlotSerializer,
    ReservationSerializer,
    ReservationCreateSerializer,
    ReservationCancelResponseSerializer
)
from booking.services import (
    BookingConflict,
    BookingError,
    cancel_reservation
)


class HealthCheckAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({
            "status": "ok",
            "service": "smart-booking"
        })


class ServiceOfferingViewSet(ModelViewSet):
    # queryset = ServiceOffering.objects.filter(
    #     is_active=True
    # )

    # serializer_class = ServiceOfferingSerializer
    permission_classes = [IsProviderOrReadOnly]
    pagination_class = ServiceOfferingPagination
    
    def get_queryset(self):
        queryset = ServiceOffering.objects.all()

        if self.action in ["list", "retrieve"]:
            return queryset

        return queryset.filter(is_active=True, provider__user=self.request.user)

    def get_serializer_class(self):
        print("Current action:", self.action)
        if self.action == "retrieve":
            return ServiceDetailSerializer

        return ServiceOfferingSerializer

    def perform_create(self, serializer):
        try:
            provider = ProviderProfile.objects.get(
                user=self.request.user
            )
        except ProviderProfile.DoesNotExist:
            raise PermissionDenied(
                "Only providers can create services."
            )

        serializer.save(provider=provider)

    def destroy(self, request, *args, **kwargs):
        raise MethodNotAllowed("DELETE")

    def list(self, request, *args, **kwargs):
        print("query param", request.query_params)
        print("search:", request.query_params.get("search"))

        return super().list(request, *args, **kwargs)

    @action(
        detail=True,
        methods=["post"],
        url_path="deactivate"
    )
    def deactivate(self, request, pk=None):
        service = self.get_object()

        service.is_active = False
        service.save(update_fields=["is_active"])

        return Response(
            {"message": "Serivice deactivated."},
            status=status.HTTP_200_OK
        )

    filter_backends = [
        DjangoFilterBackend,
        filters.SearchFilter,
        filters.OrderingFilter
    ]

    filterset_class = ServiceOfferingFilter

    search_fields = [
        "title",
        "description"
    ]

    ordering_fields = [
        "price",
        "title",
        "created_at"
    ]

    ordering = [
        "-created_at",
        "-id"
    ]


class ProviderViewSet(ReadOnlyModelViewSet):
    permission_classes = [AllowAny]

    queryset = ProviderProfile.objects.all()

    def get_queryset(self):
        return ProviderProfile.objects.select_related(
            "user"
        ).prefetch_related(
            "services"
        )

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ProviderDetailSerializer

        return ProviderProfileSerializer


class AvailabilitySlotViewSet(ModelViewSet):
    permission_classes = [IsProviderOrReadOnly]
    serializer_class = AvailabilitySlotSerializer

    queryset = AvailabilitySlot.objects.all()

    def get_queryset(self):
        queryset = AvailabilitySlot.objects.select_related(
            "provider__user"
        )

        if self.action in ["list", "retrieve"]:
            return queryset.filter(
                is_active=True
            ).order_by("start_at")

        return queryset.filter(
            provider__user=self.request.user
        ).order_by("start_at")

    def perform_create(self, serializer):
        try:
            provider = ProviderProfile.objects.get(
                user=self.request.user
            )
        except ProviderProfile.DoesNotExist:
            raise PermissionDenied(
                "Only providers can create slots."
            )
        serializer.save(provider=provider)


class WhoAmIAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response({
            "id": request.user.id,
            "username": request.user.get_username(),
            "is_authenticated": request.user.is_authenticated,
            "authentication_type": (
                type(request.successful_authenticator).__name__
            ),
        })


class ReservationViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet
):
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Reservation.objects.filter(
                customer=self.request.user
            ).select_related(
                "service",
                "slot",
                "customer"
            ).order_by(
                "-created_at",
                "-id"
            )
        )

    def get_serializer_class(self):
        if self.action == "create":
            return ReservationCreateSerializer

        return ReservationSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        serializer.is_valid(
            raise_exception=True
        )

        reservation = serializer.save()

        response_serializer = ReservationSerializer(
            reservation,
            context=self.get_serializer_context()
        )

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED
        )

    @extend_schema(
        summary="Cancel a reservation",
        description="Cancel an upcoming reservation.",
        request=None,
        responses={
            200: ReservationCancelResponseSerializer,
            401: None,
            404: None,
            409: None,
        },
    )
    @action(
        detail=True,
        methods=["post"],
        url_path="cancel",
    )
    def cancel(self, request, pk=None):
        reservation = self.get_object()

        try:
            reservation = cancel_reservation(
                reservation=reservation,
                customer=request.user,
            )

        except BookingConflict as exc:
            raise ConflictException(str(exc))

        except BookingError as exc:
            raise ValidationError(str(exc))

        return Response(
            {
                "id": reservation.pk,
                "status": reservation.status,
                "message": "Reservation cancelled.",
            },
            status=status.HTTP_200_OK,
        )



# ====================== old ========================
'''

class ServicesListApiView(
    mixins.ListModelMixin,
    mixins.CreateModelMixin,
    generics.GenericAPIView
):
    serializer_class = ServiceOfferingSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return ServiceOffering.objects.filter(is_active=True).order_by("id")

    def get(self, request, *args, **kwargs):
        return self.list(request, *args, **kwargs)

    def post(self, request, *args, **kwargs):
        return self.create(request, *args, **kwargs)


class ServicesListV2ApiView(
    generics.ListCreateAPIView
):
    serializer_class = ServiceOfferingSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return ServiceOffering.objects.filter(is_active=True).order_by("id")


class ServiceDetailAPIView(APIView):
    permission_classes = [AllowAny]


    def get_object(self, pk):
        return get_object_or_404(
            ServiceOffering,
            pk=pk,
            is_active=True,
        )


    def get(self, request, pk):
        service = self.get_object(pk)
        
        serializer = ServiceOfferingSerializer(service)

        return Response(serializer.data)

    def put(self, request, pk):
        service = self.get_object(pk)

        serializer = ServiceOfferingSerializer(
            service,
            data=request.data,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)

    def patch(self, request, pk):
        service = self.get_object(pk)

        serializer = ServiceOfferingSerializer(
            service,
            data=request.data,
            partial=True,
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(serializer.data)


class ServiceDetailV2APIView(generics.RetrieveUpdateAPIView):
    queryset = ServiceOffering.objects.filter(
        is_active=True
    )

    serializer_class = ServiceOfferingSerializer
    permission_classes = [AllowAny]


'''