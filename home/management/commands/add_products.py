from django.core.management.base import BaseCommand
from home.models import Product
from decimal import Decimal

PRODUCTS = [
    ("Rice 1kg", "65"),
    ("Basmati Rice 1kg", "120"),
    ("Wheat Flour 1kg", "55"),
    ("Sugar 1kg", "48"),
    ("Salt 1kg", "25"),
    ("Toor Dal 1kg", "150"),
    ("Urad Dal 1kg", "130"),
    ("Moong Dal 1kg", "115"),
    ("Chana Dal 1kg", "90"),
    ("Rava 1kg", "55"),
    ("Maida 1kg", "50"),
    ("Besan 1kg", "95"),
    ("Cooking Oil 1L", "160"),
    ("Sunflower Oil 1L", "155"),
    ("Groundnut Oil 1L", "190"),
    ("Ghee 500ml", "300"),
    ("Milk 1L", "60"),
    ("Curd 500g", "35"),
    ("Butter 100g", "60"),
    ("Cheese 200g", "120"),
    ("Tea Powder 250g", "110"),
    ("Coffee Powder 200g", "140"),
    ("Horlicks 500g", "230"),
    ("Bournvita 500g", "220"),
    ("Biscuits Pack", "30"),
    ("Bread", "40"),
    ("Rusk Pack", "45"),
    ("Noodles Pack", "15"),
    ("Pasta 500g", "65"),
    ("Tomato Sauce", "90"),
    ("Tamarind 250g", "45"),
    ("Chilli Powder 200g", "70"),
    ("Turmeric Powder 200g", "55"),
    ("Coriander Powder 200g", "60"),
    ("Pepper 100g", "90"),
    ("Mustard 100g", "30"),
    ("Jeera 100g", "55"),
    ("Cardamom 50g", "100"),
    ("Cashew 250g", "220"),
    ("Almond 250g", "250"),
    ("Groundnut 500g", "100"),
    ("Potato 1kg", "40"),
    ("Onion 1kg", "45"),
    ("Tomato 1kg", "35"),
    ("Apple 1kg", "180"),
    ("Orange 1kg", "100"),
    ("Banana 1 Dozen", "60"),
    ("Bath Soap", "40"),
    ("Shampoo 180ml", "120"),
    ("Toothpaste 150g", "100"),
]


class Command(BaseCommand):
    help = "Create exactly 50 products with prices"

    def handle(self, *args, **kwargs):

        names = [name for name, price in PRODUCTS]

        for name, price in PRODUCTS:
            product = Product.objects.filter(name=name).first()

            if product:
                product.price = Decimal(price)
                product.save()
            else:
                Product.objects.create(
                    name=name,
                    price=Decimal(price)
                )

        # Remove products that are not in this 50-product list.
        Product.objects.exclude(name__in=names).delete()

        self.stdout.write(
            self.style.SUCCESS(
                f"Completed: {Product.objects.count()} products available."
            )
        )