# myapp/management/commands/check_properties.py
from django.core.management.base import BaseCommand
from products.models import Product, Property
import re

class Command(BaseCommand):
    help = 'Check properties of products and print product names if property name contains "کارتن"'

    def handle(self, *args, **options):
        # Get all products
        products = Product.objects.all()



        for product in products:

            if product.weight:
                # Check if the product has a property with a name containing "کارتن"
                has_property = Property.objects.filter(product=product, name__icontains="کارتن").first()

                if has_property:
                    # Use regex to extract the numerical part from the property value
                    value = has_property.value
                    numerical_part = re.findall(r'\d+', value)
                    if numerical_part:
                        numerical_value = int(numerical_part[0])
                        product.pack_weight = numerical_value * product.weight + 1000
                        product.save()
                        print("pack weight get the value successfully")

                    else:
                        self.stdout.write(
                            f'Product "{product.title}" has property containing "کارتن" but no numerical value found')



