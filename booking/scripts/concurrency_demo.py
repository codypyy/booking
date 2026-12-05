from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.contrib.auth import get_user_model
from django.db import connections, transaction, IntegrityError

from booking.models import (
    AvailabilitySlot,
    Reservation,
    ServiceOffering,
)
from booking.services import (
    BookingConflict,
    BookingError,
    create_reservation,
)
from booking.scripts.seed_demo import prepare_demo


# def run_test():
#     demo = prepare_demo()

#     User = get_user_model()

#     barrier = Barrier(2)

#     def book(customer_id):
#         try:
#             customer = User.objects.get(pk=customer_id)

#             service = ServiceOffering.objects.get(pk=demo["service_id"])

#             slot = AvailabilitySlot.objects.get(pk=demo["slot_id"])

#             barrier.wait(timeout=10)

#             reservation = create_reservation(
#                 customer=customer,
#                 service=service,
#                 slot=slot,
#                 start_at=demo["start_at"],
#             )

#             return {
#                 "customer": customer.username,
#                 "status": "success",
#                 "reservation_id": reservation.pk,
#             }

#         except BookingConflict as exc:
#             return {
#                 "customer_id": customer_id,
#                 "status": "conflict",
#                 "error": str(exc),
#             }

#         except BookingError as exc:
#             return {
#                 "customer_id": customer_id,
#                 "status": "business_error",
#                 "error": str(exc),
#             }

#         except Exception as exc:
#             return {
#                 "customer_id": customer_id,
#                 "status": "unexpected_error",
#                 "error_type": type(exc).__name__,
#                 "error": str(exc),
#             }

#         finally:
#             connections.close_all()

#     with ThreadPoolExecutor(max_workers=2) as executor:
#         results = list(
#             executor.map(
#                 book,
#                 demo["customer_ids"],
#             )
#         )

#     end_at = demo["start_at"] + __import__(
#         "datetime"
#     ).timedelta(minutes=30)

#     reservations = Reservation.objects.filter(
#         slot__provider_id=demo["provider_id"],
#         status=Reservation.Status.CONFIRMED,
#         start_at__lt=end_at,
#         end_at__gt=demo["start_at"],
#     )

#     print("\nThread results:")
#     for result in results:
#         print(result)

#     print("\nDatabase verification:")
#     print("Confirmed reservations:", reservations.count())
#     print("Reservation IDs:", list(
#         reservations.values_list("pk", flat=True)
#     ))

#     return results


def run_test():
    demo = prepare_demo()

    customer = get_user_model().objects.get(
        pk=demo["customer_ids"][0]
    )

    start_at = demo["start_at"]

    try:
        with transaction.atomic():
            Reservation.objects.create(
                customer=customer,
                service_id=demo["service_id"],
                slot_id=demo["slot_id"],
                start_at=start_at,
                end_at=start_at + timedelta(minutes=30),
                total_price=100000,
                status=Reservation.Status.CONFIRMED,
            )

    except IntegrityError as exc:
        print("Database rejected invalid data.")
        print(type(exc).__name__)

    else:
        raise AssertionError(
            "Constraint did not reject invalid reservation."
        )