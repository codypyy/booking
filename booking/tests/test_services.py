from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from booking.models import (
    AvailabilitySlot,
    ProviderProfile,
    Reservation,
    ServiceOffering,
)
from booking.services import (
    BookingConflict,
    create_reservation,
)


class ReservationServiceTests(TestCase):

    def setUp(self):
        User = get_user_model()

        self.customer_a = User.objects.create_user(
            username="test_customer_a",
            password="TestPassword123!",
        )

        self.customer_b = User.objects.create_user(
            username="test_customer_b",
            password="TestPassword123!",
        )

        provider_user = User.objects.create_user(
            username="test_provider",
            password="TestPassword123!",
        )

        self.provider = ProviderProfile.objects.create(
            user=provider_user,
            bio="Test provider",
            is_verified=True,
        )

        self.service = ServiceOffering.objects.create(
            provider=self.provider,
            title="Test service",
            description="Service for automated tests",
            duration_minutes=30,
            price=100000,
            is_active=True,
        )

        self.start_at = timezone.now() + timedelta(days=7)

        self.slot = AvailabilitySlot.objects.create(
            provider=self.provider,
            start_at=self.start_at,
            end_at=self.start_at + timedelta(hours=2),
            is_active=True,
        )

    def test_create_reservation_successfully(self):
        reservation = create_reservation(
            customer=self.customer_a,
            service=self.service,
            slot=self.slot,
            start_at=self.start_at,
        )

        self.assertEqual(
            reservation.status,
            Reservation.Status.CONFIRMED,
        )

        self.assertEqual(
            reservation.total_price,
            self.service.price,
        )

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )

    def test_prevent_overlapping_reservation(self):
        create_reservation(
            customer=self.customer_a,
            service=self.service,
            slot=self.slot,
            start_at=self.start_at,
        )

        with self.assertRaises(BookingConflict):
            create_reservation(
                customer=self.customer_b,
                service=self.service,
                slot=self.slot,
                start_at=self.start_at,
            )

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )