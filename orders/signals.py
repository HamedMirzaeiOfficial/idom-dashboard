from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from .models import Order
import uuid


@receiver(post_save, sender=Order)
def set_order_code(sender, instance, created, *args, **kwargs):
    if not instance.code:
        code = 'alp-' + str(uuid.uuid1().int)[:8]
        while Order.objects.filter(code=code).exists():
            code = 'alp-' + str(uuid.uuid1().int)[:8]
        instance.code = code
        instance.save()