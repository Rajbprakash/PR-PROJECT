from django.core.management.base import BaseCommand
from home.models import Student, Employee, Department, Product


class Command(BaseCommand):
    help = "Create sample project data without deleting existing records"

    def handle(self, *args, **kwargs):

        # 1. Create departments until total reaches 6
        department_names = [
            "Sales", "Human Resources", "IT",
            "Finance", "Marketing", "Operations"
        ]

        for name in department_names:
            if Department.objects.count() >= 6:
                break
            Department.objects.get_or_create(name=name)

        departments = list(Department.objects.all())

        # 2. Create students until total reaches 150
        first_names = [
            "Arun", "Bala", "Siva", "Akash", "Karthik",
            "Ravi", "Kumar", "Priya", "Divya", "Anitha",
            "Meena", "Vijay", "Rahul", "Naveen", "Deepa"
        ]

        while Student.objects.count() < 150:
            number = Student.objects.count() + 1
            name = first_names[(number - 1) % len(first_names)]

            Student.objects.get_or_create(
                email=f"student{number:03d}@example.com",
                defaults={
                    "name": f"{name} {number}",
                    "age": 18 + (number % 10)
                }
            )

        # 3. Create employees until total reaches 50
        employee_names = [
            "Suresh", "Manoj", "Ramesh", "Priya", "Kavitha",
            "Vimal", "Geetha", "Santhosh", "Deepak", "Lakshmi"
        ]

        while Employee.objects.count() < 50:
            number = Employee.objects.count() + 1
            name = employee_names[(number - 1) % len(employee_names)]

            Employee.objects.get_or_create(
                email=f"employee{number:03d}@example.com",
                defaults={
                    "name": f"{name} {number}",
                    "age": 21 + (number % 20),
                    "department": departments[(number - 1) % len(departments)]
                }
            )

        # 4. Supermarket products
        product_names = [
            "Rice 1kg", "Wheat Flour 1kg", "Sugar 1kg",
            "Toor Dal 1kg", "Moong Dal 1kg", "Cooking Oil 1L",
            "Sunflower Oil 1L", "Salt 1kg", "Tea Powder 250g",
            "Coffee Powder 200g", "Milk 1L", "Curd 500g",
            "Butter 100g", "Cheese 200g", "Bread",
            "Biscuits", "Chocolate", "Noodles",
            "Tomato Sauce", "Jam", "Corn Flakes",
            "Oats 500g", "Rava 1kg", "Maida 1kg",
            "Chilli Powder", "Turmeric Powder", "Coriander Powder",
            "Pepper 100g", "Bath Soap", "Shampoo",
            "Toothpaste", "Toothbrush", "Detergent Powder",
            "Dish Wash Liquid", "Floor Cleaner", "Hand Wash",
            "Tissue Paper", "Water Bottle", "Soft Drink",
            "Fruit Juice", "Potato Chips", "Popcorn",
            "Peanuts", "Cashew Nuts", "Almonds",
            "Apple", "Orange", "Banana",
            "Potato", "Onion"
        ]

        for name in product_names:
            if Product.objects.count() >= 50:
                break
            Product.objects.get_or_create(name=name)

        self.stdout.write(
            self.style.SUCCESS(
                "Sample data created successfully!"
            )
        )
        self.stdout.write(f"Students: {Student.objects.count()}")
        self.stdout.write(f"Employees: {Employee.objects.count()}")
        self.stdout.write(f"Departments: {Department.objects.count()}")
        self.stdout.write(f"Products: {Product.objects.count()}")