from datetime import datetime, time, timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from booking.models import (
    AvailabilitySlot,
    ProviderProfile,
    Reservation,
    ServiceOffering,
)


def prepare_demo():
    User = get_user_model()

    provider_user, _ = User.objects.get_or_create(
        username="booking_demo_provider"
    )

    customer_a, _ = User.objects.get_or_create(
        username="customer_a"
    )

    customer_b, _ = User.objects.get_or_create(
        username="customer_b"
    )

    provider, _ = ProviderProfile.objects.get_or_create(
        user=provider_user,
        defaults={
            "bio": "Concurrency demo provider",
            "is_verified": True,
        },
    )

    service, _ = ServiceOffering.objects.get_or_create(
        provider=provider,
        title="Concurrency Demo Service",
        defaults={
            "description": "Booking test service",
            "duration_minutes": 30,
            "price": 100000,
            "is_active": True,
        },
    )

    if not service.is_active or service.duration_minutes != 30:
        raise RuntimeError(
            "Demo service configuration changed."
        )

    for day_offset in range(14, 45):
        target_date = (
            timezone.localdate()
            + timedelta(days=day_offset)
        )

        start_at = timezone.make_aware(
            datetime.combine(target_date, time(10, 0)),
            timezone.get_current_timezone(),
        )

        slot_end = start_at + timedelta(hours=1)

        slot, _ = AvailabilitySlot.objects.get_or_create(
            provider=provider,
            start_at=start_at,
            end_at=slot_end,
            defaults={"is_active": True},
        )

        if not slot.is_active:
            continue

        has_conflict = Reservation.objects.filter(
            slot__provider=provider,
            status=Reservation.Status.CONFIRMED,
            start_at__lt=start_at + timedelta(minutes=30),
            end_at__gt=start_at,
        ).exists()

        if not has_conflict:
            return {
                "customer_ids": [
                    customer_a.pk,
                    customer_b.pk,
                ],
                "service_id": service.pk,
                "slot_id": slot.pk,
                "provider_id": provider.pk,
                "start_at": start_at,
            }

    raise RuntimeError("No free demo slot found.")