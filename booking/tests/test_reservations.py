from rest_framework import status
from rest_framework.test import APITestCase

from booking.models import Reservation
from booking.services import create_reservation
from booking.tests.factories import create_booking_data


class ReservationAPITests(APITestCase):

    url = "/api/v1/reservation/"

    def setUp(self):
        data = create_booking_data()

        self.customer_a = data["customer_a"]
        self.customer_b = data["customer_b"]
        self.provider = data["provider"]
        self.service = data["service"]
        self.slot = data["slot"]
        self.start_at = data["start_at"]

        self.payload = {
            "service": self.service.pk,
            "slot": self.slot.pk,
            "start_at": self.start_at.isoformat(),
        }

    def create_reservation_for(self, customer):
        return create_reservation(
            customer=customer,
            service=self.service,
            slot=self.slot,
            start_at=self.start_at,
        )

    def test_guest_cannot_create_reservation(self):
        response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )

        self.assertIn(
            response.status_code,
            [
                status.HTTP_401_UNAUTHORIZED,
                status.HTTP_403_FORBIDDEN,
                status.HTTP_404_NOT_FOUND,
            ],
        )

        self.assertEqual(
            Reservation.objects.count(),
            0,
        )

    def test_authenticated_customer_can_book(self):
        self.client.force_authenticate(
            user=self.customer_a
        )
        
        self.payload["customer"] = self.customer_a.pk

        response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )
        print(response.status_code)
        print(response)

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )

        reservation = Reservation.objects.get()

        self.assertEqual(
            reservation.customer_id,
            self.customer_a.pk,
        )

        self.assertEqual(
            reservation.service_id,
            self.service.pk,
        )

        self.assertEqual(
            reservation.total_price,
            self.service.price,
        )

        self.assertEqual(
            reservation.status,
            Reservation.Status.CONFIRMED,
        )

    def test_overlapping_reservation_returns_409(self):
        self.client.force_authenticate(
            user=self.customer_a
        )

        self.payload["customer"] = self.customer_a.pk

        first_response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            first_response.status_code,
            status.HTTP_201_CREATED,
            first_response.data,
        )

        self.client.force_authenticate(
            user=self.customer_b
        )

        self.payload["customer"] = self.customer_b.pk

        second_response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_409_CONFLICT,
            second_response.data,
        )

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )

    def test_customer_cannot_view_other_reservation(self):
        reservation = self.create_reservation_for(
            self.customer_a
        )

        self.client.force_authenticate(
            user=self.customer_b
        )

        response = self.client.get(
            f"{self.url}{reservation.pk}/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    def test_customer_cannot_cancel_other_reservation(self):
        reservation = self.create_reservation_for(
            self.customer_a
        )

        self.client.force_authenticate(
            user=self.customer_b
        )

        response = self.client.post(
            f"{self.url}{reservation.pk}/cancel/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CONFIRMED,
        )

    def test_customer_only_sees_own_reservations(self):
        reservation = self.create_reservation_for(
            self.customer_a
        )

        self.client.force_authenticate(
            user=self.customer_b
        )

        response = self.client.get(self.url)

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
        )

        if isinstance(response.data, dict):
            results = response.data["results"]
        else:
            results = response.data

        reservation_ids = [
            item["id"] for item in results
        ]
        
        # reservation_ids = []
        # for item in results:
        #     reservation_ids.append(item["id"])

        self.assertNotIn(
            reservation.pk,
            reservation_ids,
        )

        self.assertEqual(
            len(results),
            0,
        )

    def test_customer_can_cancel_own_reservation(self):
        reservation = self.create_reservation_for(
            self.customer_a
        )

        self.client.force_authenticate(
            user=self.customer_a
        )

        response = self.client.post(
            f"{self.url}{reservation.pk}/cancel/"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            response.data,
        )

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CANCELLED,
        )

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )

    def test_cancel_is_idempotent(self):
        reservation = self.create_reservation_for(
            self.customer_a
        )

        self.client.force_authenticate(
            user=self.customer_a
        )

        url = f"{self.url}{reservation.pk}/cancel/"

        first_response = self.client.post(url)
        second_response = self.client.post(url)

        self.assertEqual(
            first_response.status_code,
            status.HTTP_200_OK,
        )

        self.assertEqual(
            second_response.status_code,
            status.HTTP_200_OK,
        )

        reservation.refresh_from_db()

        self.assertEqual(
            reservation.status,
            Reservation.Status.CANCELLED,
        )

        self.assertEqual(
            Reservation.objects.count(),
            1,
        )

    def test_cancelled_time_can_be_booked_again(self):
        reservation = self.create_reservation_for(
            self.customer_a
        )

        self.client.force_authenticate(
            user=self.customer_a
        )

        cancel_response = self.client.post(
            f"{self.url}{reservation.pk}/cancel/"
        )

        self.assertEqual(
            cancel_response.status_code,
            status.HTTP_200_OK,
        )

        self.client.force_authenticate(
            user=self.customer_b
        )

        self.payload["customer"] = self.customer_b.pk
        
        response = self.client.post(
            self.url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )

        self.assertEqual(
            Reservation.objects.count(),
            2,
        )

        self.assertEqual(
            Reservation.objects.filter(
                status=Reservation.Status.CONFIRMED
            ).count(),
            1,
        )

        self.assertEqual(
            Reservation.objects.filter(
                status=Reservation.Status.CANCELLED
            ).count(),
            1,
        )
