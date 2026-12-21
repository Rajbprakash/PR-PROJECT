import os
import re
import time
import requests

from django.core.management.base import BaseCommand
from django.core.files.base import ContentFile

from home.models import Product


PRODUCT_IMAGES = {
    "Rice 1kg": "white rice grains",
    "Wheat Flour 1kg": "wheat flour atta",
    "Sugar 1kg": "white granulated sugar",
    "Toor Dal 1kg": "toor dal pigeon peas",
    "Moong Dal 1kg": "green moong dal",
    "Cooking Oil 1L": "cooking oil bottle",
    "Sunflower Oil 1L": "sunflower oil bottle",
    "Salt 1kg": "white table salt",
    "Tea Powder 250g": "black tea powder",
    "Coffee Powder 200g": "ground coffee powder",
    "Milk 1L": "milk bottle",
    "Curd 500g": "plain yogurt curd",
    "Butter 100g": "butter block",
    "Cheese 200g": "cheese slices",
    "Bread": "white bread loaf",
    "Biscuits": "biscuits packet",
    "Chocolate": "chocolate bar",
    "Noodles": "instant noodles packet",
    "Tomato Sauce": "tomato ketchup bottle",
    "Jam": "fruit jam jar",
    "Corn Flakes": "corn flakes cereal",
    "Oats 500g": "rolled oats",
    "Rava 1kg": "semolina rava",
    "Maida 1kg": "refined wheat flour",
    "Chilli Powder": "red chilli powder",
    "Turmeric Powder": "turmeric powder",
    "Coriander Powder": "coriander powder",
    "Pepper 100g": "black pepper",
    "Bath Soap": "bath soap bar",
    "Shampoo": "shampoo bottle",
    "Toothpaste": "toothpaste tube",
    "Toothbrush": "toothbrush product",
    "Detergent Powder": "detergent powder packet",
    "Dish Wash Liquid": "dishwashing liquid bottle",
    "Floor Cleaner": "floor cleaner bottle",
    "Hand Wash": "liquid hand wash bottle",
    "Tissue Paper": "tissue paper box",
    "Water Bottle": "mineral water bottle",
    "Soft Drink": "soft drink bottle",
    "Fruit Juice": "fruit juice bottle",
    "Potato Chips": "potato chips packet",
    "Popcorn": "popcorn bowl",
    "Peanuts": "raw peanuts",
    "Cashew Nuts": "cashew nuts",
    "Almonds": "almonds nuts",
    "Apple": "red apple fruit",
    "Orange": "fresh orange fruit",
    "Banana": "yellow banana fruit",
    "Potato": "fresh potatoes",
    "Onion": "red onions"
}

def download_image(search_term, used_images):

    url = "https://commons.wikimedia.org/w/api.php"

    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": "filetype:bitmap " + search_term,
        "gsrnamespace": 6,
        "gsrlimit": 10,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": 600,
        "format": "json"
    }

    headers = {
        "User-Agent": "PRProjectProductImages/1.0"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    pages = data.get("query", {}).get("pages", {})

    for page in pages.values():

        title = page.get("title")

        if title in used_images:
            continue

        image_info = page.get("imageinfo", [])

        if not image_info:
            continue

        image_url = image_info[0].get("thumburl")

        if not image_url:
            image_url = image_info[0].get("url")

        if not image_url:
            continue

        image_response = requests.get(
            image_url,
            headers=headers,
            timeout=30
        )

        image_response.raise_for_status()

        if not image_response.headers.get(
            "Content-Type", ""
        ).startswith("image/"):
            continue

        used_images.add(title)

        return image_response.content

    return None


class Command(BaseCommand):

    help = "Download separate real images for 50 products"

    def handle(self, *args, **kwargs):

        products = Product.objects.all()

        used_images = set()

        success = 0
        failed = 0

        for product in products:

            name = product.name.strip()

            search_term = PRODUCT_IMAGES.get(name)

            if not search_term:
                self.stdout.write(
                    self.style.WARNING(
                        f"Not found in image list: {name}"
                    )
                )
                failed += 1
                continue

            try:

                self.stdout.write(
                    f"Downloading: {name}"
                )

                image_data = download_image(
                    search_term,
                    used_images
                )

                if not image_data:
                    failed += 1

                    self.stdout.write(
                        self.style.WARNING(
                            f"Image not found: {name}"
                        )
                    )
                    continue

                if product.image:
                    product.image.delete(save=False)

                filename = (
                    f"product_{product.id}.jpg"
                )

                product.image.save(
                    filename,
                    ContentFile(image_data),
                    save=True
                )

                success += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Image added: {name}"
                    )
                )

                time.sleep(0.5)

            except Exception as error:

                failed += 1

                self.stdout.write(
                    self.style.ERROR(
                        f"Failed: {name} - {error}"
                    )
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"Completed! Success: {success}, Failed: {failed}"
            )
        )