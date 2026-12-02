import time

from datetime import timedelta

from django.utils import timezone

from booking.models import Reservation


class BookingError(Exception):
    pass


def create_reservation(*, customer, service, slot, start_at):

    if not customer.is_authenticated:
        raise BookingError(
            "Authentication is required."
        )

    if not service.is_active:
        raise BookingError(
            "This service is not active."
        )

    if service.provider_id is None:
        raise BookingError(
            "This service has no provider."
        )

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
        and end_at > slot.end_at
    ):
        raise BookingError(
            "Reservation is outside the selected slot."
        )

    has_overlap = Reservation.objects.filter(
        slot__provider_id=service.provider_id,
        status=Reservation.Status.CONFIRMED,
        start_at__lt=end_at,
        end_at__gt=start_at
    ).exists()

    if has_overlap:
        raise BookingError(
            "The time is already reserved."
        )

    time.sleep(3)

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
