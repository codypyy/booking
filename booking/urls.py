from django.urls import path

from rest_framework.routers import DefaultRouter

from booking.views import (
    HealthCheckAPIView,
    WhoAmIAPIView,

    ServiceOfferingViewSet,
    ProviderViewSet, 
    AvailabilitySlotViewSet,

    ReservationViewSet,
)

router = DefaultRouter()

router.register(
    r"services",
    ServiceOfferingViewSet,
    basename="service"
)

router.register(
    r"providers",
    ProviderViewSet,
    basename="provider",
)

router.register(
    r"slots",
    AvailabilitySlotViewSet,
    basename="slot",
)

router.register(
    r"reservation",
    ReservationViewSet,
    basename="reservation",
)

urlpatterns = [
    path("health/", HealthCheckAPIView.as_view(), name="api-health"),
    path("whoami/", WhoAmIAPIView.as_view(), name="api-whoami"),
] + router.urls





    # path("services/", ServicesListApiView.as_view(), name="service-list"),
    # path("services2/", ServicesListV2ApiView.as_view(), name="service-list2"),
    # path("services/<int:pk>/", ServiceDetailAPIView.as_view(), name="service-detail"),
    # path("services2/<int:pk>/", ServiceDetailV2APIView.as_view(), name="service-detail2"),