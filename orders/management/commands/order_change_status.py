from django.core.management.base import BaseCommand
from orders.models import Order
from django.utils import timezone
from datetime import timedelta

class Command(BaseCommand):
    help = 'Change status of orders to Canceled after 4 hours'

    def handle(self, *args, **options):
        now = timezone.now()
        four_hours_ago = now - timedelta(hours=4)
        
        orders = Order.objects.all()
        for order in orders:
            if order.created_at < four_hours_ago:
                if not order.paid_time and not order.is_paid:
                    order.shipping_status = 'Canceled'
                    self.stdout.write(self.style.SUCCESS(f'Order {order.id} status changed to Canceled'))