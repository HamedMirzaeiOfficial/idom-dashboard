from django.db.models.signals import post_save, post_delete, pre_save
from django.dispatch import receiver
from .models import User


@receiver(post_save, sender=User)
def set_username(sender, instance, created, *args, **kwargs):
    if created:
        instance.username = instance.email
        instance.save()