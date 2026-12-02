from django.contrib.auth import get_user_model
from django.db import connections
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from booking.models import *
from booking.services import *

def run_test():

    User = get_user_model()

    customer_a = User.objects.get(username="customer_a")
    customer_b = User.objects.get(username="customer_b")

    start_at = timezone.now() + timedelta(days=1)
    start_at = start_at.replace(minute=0,second=0,microsecond=0)


    service = ServiceOffering.objects.last()
    slot = AvailabilitySlot.objects.last()

    barrier = Barrier(2)

    def book(customer_id):
        try:
            customer = User.objects.get(pk=customer_id)
            selected_service = ServiceOffering.objects.get(pk=service.pk)
            selected_slot = AvailabilitySlot.objects.get(pk=slot.pk)
            barrier.wait(timeout=10)
            reservation = create_reservation(customer=customer,service=selected_service, slot= selected_slot,start_at= start_at)
            return f"success {reservation.pk}"
        except BookingError as exc:
            return f"failed: {exc}"
        finally:   
            connections.close_all()


    with ThreadPoolExecutor(max_workers=2) as executer:
        result = list(executer.map(book, [customer_a.pk, customer_b.pk]))

    print(result)
