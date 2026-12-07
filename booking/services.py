import time

from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

from booking.models import Reservation, ServiceOffering, ProviderProfile, AvailabilitySlot


User = get_user_model()

class BookingError(Exception):
    pass


class BookingConflict(BookingError):
    pass


@transaction.atomic
def create_reservation(*, customer, service, slot, start_at):
    try:
        customer_pk = int(customer)
        customer = User.objects.get(pk=customer_pk)
    except:
        pass

    if not customer.is_authenticated:
        raise BookingError(
            "Authentication is required."
        )

    if not service.is_active:
        raise BookingError(
            "This service is not active."
        )

    service_id = service.pk
    slot_id = slot.pk

    provider_id = ServiceOffering.objects.values_list(
        "provider_id", flat=True
    ).get(pk=service_id)

    if provider_id is None:
        raise BookingError(
            "This service has no provider."
        )

    ProviderProfile.objects.select_for_update().get(
        pk=provider_id
    )

    service = ServiceOffering.objects.get(pk=service_id)
    slot = AvailabilitySlot.objects.get(pk=slot_id)

    if service.provider_id != provider_id:
        raise BookingConflict("Service provider changed.")

    if not slot.is_active:
        raise BookingError(
            "This slot is not active."
        )

    if service.provider_id != slot.provider_id:
        raise BookingError(
            "Service and slot must have the same provider."
        )

    if timezone.is_naive(start_at):
        raise BookingError(
            "Start tiem must be timezone-aware."
        )

    if start_at <= timezone.now():
        raise BookingError(
            "Reservation must be in the future."
        )

    if service.duration_minutes <= 0:
        raise BookingError(
            "Service duration is invalid"
        )

    end_at = start_at + timedelta(minutes=service.duration_minutes)

    if (
        start_at < slot.start_at
        or end_at > slot.end_at
    ):
        raise BookingError(
            "Reservation is outside the selected slot."
        )

    has_overlap = Reservation.objects.filter(
        slot__provider_id=provider_id,
        status=Reservation.Status.CONFIRMED,
        start_at__lt=end_at,
        end_at__gt=start_at
    ).exists()

    if has_overlap:
        raise BookingConflict(
            "The time is already reserved."
        )

    reservation = Reservation.objects.create(
        customer=customer,
        service=service,
        slot=slot,
        start_at=start_at,
        end_at=end_at,
        total_price=service.price,
        status=Reservation.Status.CONFIRMED
    )

    return reservation


@transaction.atomic
def cancel_reservation(*, reservation, customer):

    if not customer or not customer.is_authenticated:
        raise BookingError("Authentication required.")

    provider_id = reservation.slot.provider_id

    ProviderProfile.objects.select_for_update().get(
        pk=provider_id
    )

    reservation = (
        Reservation.objects
        .select_for_update()
        .select_related("slot")
        .get(pk=reservation.pk)
    )

    if reservation.slot.provider_id != provider_id:
        raise BookingConflict("Provider changed.")

    if reservation.customer_id != customer.pk:
        raise BookingError("Reservation not found.")

    if reservation.status == Reservation.Status.CANCELLED:
        return reservation

    if reservation.status != Reservation.Status.CONFIRMED:
        raise BookingConflict(
            "Only confirmed reservations can be cancelled."
        )

    if reservation.start_at <= timezone.now():
        raise BookingConflict(
            "Started reservations cannot be cancelled."
        )

    reservation.status = Reservation.Status.CANCELLED
    reservation.save(update_fields=["status"])

    return reservation