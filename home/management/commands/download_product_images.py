import requests
import time
import re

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
    "Onion": "red onions",
}


def clean_text(value):
    return re.sub(
        r"[^a-z0-9 ]",
        " ",
        value.lower()
    ).split()


def download_image(search_term):

    url = "https://commons.wikimedia.org/w/api.php"

    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": "filetype:bitmap " + search_term,
        "gsrnamespace": 6,
        "gsrlimit": 30,
        "prop": "imageinfo",
        "iiprop": "url|size|mime",
        "iiurlwidth": 600,
        "format": "json"
    }

    headers = {
        "User-Agent": "PRProject/1.0 (Django product image downloader)"
    }

    response = requests.get(
        url,
        params=params,
        headers=headers,
        timeout=30
    )

    response.raise_for_status()

    pages = response.json().get(
        "query", {}
    ).get("pages", {})

    keywords = set(clean_text(search_term))

    candidates = []

    for page in pages.values():

        title = page.get("title", "")
        info_list = page.get("imageinfo", [])

        if not info_list:
            continue

        info = info_list[0]

        mime = info.get("mime", "")

        if mime not in ["image/jpeg", "image/png", "image/webp"]:
            continue

        if info.get("width", 0) < 250:
            continue

        title_words = set(clean_text(title))

        score = len(keywords.intersection(title_words))

        if score < 1:
            continue

        image_url = info.get("thumburl") or info.get("url")

        if image_url:
            candidates.append(
                (score, title, image_url)
            )

    candidates.sort(
        key=lambda item: item[0],
        reverse=True
    )

    for score, title, image_url in candidates:

        image_response = requests.get(
            image_url,
            headers=headers,
            timeout=30
        )

        image_response.raise_for_status()

        if image_response.headers.get(
            "Content-Type", ""
        ).startswith("image/"):

            return image_response.content

    return None


class Command(BaseCommand):

    help = "Download images for all products"

    def handle(self, *args, **kwargs):

        products = Product.objects.all()

        success = 0
        failed = 0
        failed_products = []

        for product in products:

            name = product.name.strip()
            search_term = PRODUCT_IMAGES.get(name)

            if not search_term:
                failed += 1
                failed_products.append(name)
                continue

            try:

                self.stdout.write(
                    f"Searching: {name}"
                )

                image_data = download_image(search_term)

                if not image_data:
                    failed += 1
                    failed_products.append(name)
                    continue

                filename = f"product_{product.id}.jpg"

                product.image.save(
                    filename,
                    ContentFile(image_data),
                    save=True
                )

                success += 1

                self.stdout.write(
                    self.style.SUCCESS(
                        f"Image saved: {name}"
                    )
                )

                time.sleep(1)

            except Exception as error:

                failed += 1
                failed_products.append(name)

                self.stdout.write(
                    self.style.ERROR(
                        f"Failed: {name} - {error}"
                    )
                )

        self.stdout.write("\n----- FINAL RESULT -----")

        self.stdout.write(
            self.style.SUCCESS(f"Success: {success}")
        )

        self.stdout.write(
            self.style.WARNING(f"Failed: {failed}")
        )

        self.stdout.write("Missing Products:")

        for name in failed_products:
            self.stdout.write(
                self.style.WARNING(name)
            )