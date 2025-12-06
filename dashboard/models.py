from django.db import models


class SellControl(models.Model):
    is_open = models.BooleanField(default=True, verbose_name='آیا فروش باز است؟')


    class Meta:
        verbose_name = 'کنترل فروش'