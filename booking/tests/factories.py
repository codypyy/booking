from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from booking.models import (
    ProviderProfile,
    ServiceOffering,
    AvailabilitySlot,
)


TEST_PASSWORD = "TestPassword123!"


def create_booking_data():
    User = get_user_model()

    customer_a = User.objects.create_user(
        username="customer_a",
        password=TEST_PASSWORD,
    )

    customer_b = User.objects.create_user(
        username="customer_b",
        password=TEST_PASSWORD,
    )

    provider_user = User.objects.create_user(
        username="provider_user",
        password=TEST_PASSWORD,
    )

    provider = ProviderProfile.objects.create(
        user=provider_user,
        bio="Test provider",
        is_verified=True,
    )

    service = ServiceOffering.objects.create(
        provider=provider,
        title="Test service",
        description="Service for testing",
        duration_minutes=30,
        price=100000,
        is_active=True,
    )

    start_at = timezone.now() + timedelta(days=7)

    start_at = start_at.replace(
        minute=0,
        second=0,
        microsecond=0,
    )

    slot = AvailabilitySlot.objects.create(
        provider=provider,
        start_at=start_at,
        end_at=start_at + timedelta(hours=2),
        is_active=True,
    )

    return {
        "customer_a": customer_a,
        "customer_b": customer_b,
        "provider": provider,
        "service": service,
        "slot": slot,
        "start_at": start_at,
    }