from rest_framework import status
from rest_framework.test import APITestCase

from booking.models import Reservation
from booking.tests.factories import (
    create_booking_data,
    TEST_PASSWORD,
)


class JWTAuthenticationTests(APITestCase):

    def setUp(self):
        self.data = create_booking_data()

        self.customer = self.data["customer_a"]

        self.token_url = "/api/v1/auth/token/"
        self.reservation_url = "/api/v1/reservation/"

        self.payload = {
            "service": self.data["service"].pk,
            "slot": self.data["slot"].pk,
            "start_at": self.data["start_at"].isoformat(),
        }

    def test_login_and_create_reservation(self):

        response = self.client.post(
            self.token_url,
            {
                "username": self.customer.username,
                "password": TEST_PASSWORD,
            },
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_200_OK,
            response.data,
        )

        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)

        access_token = response.data["access"]

        self.client.credentials(
            HTTP_AUTHORIZATION=f"Bearer {access_token}"
        )

        response = self.client.post(
            self.reservation_url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_201_CREATED,
            response.data,
        )

        reservation = Reservation.objects.get()

        self.assertEqual(
            reservation.customer_id,
            self.customer.pk,
        )

    def test_invalid_token_is_rejected(self):

        self.client.credentials(
            HTTP_AUTHORIZATION="Bearer invalid-token"
        )

        response = self.client.post(
            self.reservation_url,
            self.payload,
            format="json",
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

        self.assertEqual(
            Reservation.objects.count(),
            0,
        )
