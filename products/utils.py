from .models import Product,ProductCategory
from django.shortcuts import get_object_or_404
import string
import random


def generate_product_category(request):
    context = {}  # Create a context dictionary
    return ProductCategory.objects.all().order_by('-views')
