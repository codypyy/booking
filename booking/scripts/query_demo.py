from booking.models import Reservation


def run_demo(customer_id):

    queryset = Reservation.objects.filter(
        customer_id=customer_id,
        status=Reservation.Status.CONFIRMED,
    ).order_by("-start_at")

    print("\nGenerated SQL:")
    print(queryset.query)

    print("\nExecution Plan:")
    print(queryset.explain())
