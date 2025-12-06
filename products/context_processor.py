from .utils import generate_product_category
from cart.cart import Cart
from products.models import ProductCategory
def cart(request):
	return {'cart': Cart(request)}

def product_category(request):
    return {'product_category': ProductCategory.objects.all()}

def product_category_without_parent(request):
    categories = ProductCategory.objects.filter(parent_category__isnull=True)
    return {'product_category_without_parent': categories}


def product_category_first(request):
    return {'product_category_first': generate_product_category(request)[0:4]}

def product_category_last(request):
    return {'product_category_last': generate_product_category(request)[4:7]}