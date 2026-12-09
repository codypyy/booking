from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.contrib.auth import get_user_model
from django.db import connections
from django.test import (
    TransactionTestCase,
    skipUnlessDBFeature,
)

from booking.models import (
    Reservation,
    ServiceOffering,
    AvailabilitySlot,
)

from booking.services import (
    BookingConflict,
    create_reservation,
)

from booking.tests.factories import create_booking_data


@skipUnlessDBFeature("has_select_for_update")
class ReservationConcurrencyTests(TransactionTestCase):

    def setUp(self):
        self.data = create_booking_data()

    def test_only_one_concurrent_booking_succeeds(self):

        User = get_user_model()

        barrier = Barrier(2)

        service_id = self.data["service"].pk
        slot_id = self.data["slot"].pk
        start_at = self.data["start_at"]

        customer_ids = [
            self.data["customer_a"].pk,
            self.data["customer_b"].pk,
        ]

        def book(customer_id):

            try:
                customer = User.objects.get(
                    pk=customer_id
                )

                service = ServiceOffering.objects.get(
                    pk=service_id
                )

                slot = AvailabilitySlot.objects.get(
                    pk=slot_id
                )

                barrier.wait(timeout=10)

                create_reservation(
                    customer=customer,
                    service=service,
                    slot=slot,
                    start_at=start_at,
                )

                return "success"

            except BookingConflict:
                return "conflict"

            finally:
                connections.close_all()

        with ThreadPoolExecutor(
            max_workers=2
        ) as executor:

            results = list(
                executor.map(book, customer_ids)
            )

        print("Thread results:", results)

        self.assertCountEqual(
            results,
            ["success", "conflict"],
        )

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )