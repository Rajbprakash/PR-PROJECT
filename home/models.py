from django.db import models
from django.utils.html import format_html


# =========================
# STUDENT MANAGEMENT
# =========================

class Student(models.Model):

    name = models.CharField(max_length=100)
    email = models.EmailField()
    age = models.IntegerField()

    resume = models.FileField(
        upload_to='resumes/',
        blank=True,
        null=True
    )

    profile_photo = models.ImageField(
        upload_to='profiles/',
        blank=True,
        null=True
    )

    def photo_preview(self):
        if self.profile_photo:
            return format_html(
                '<img src="{}" width="100" height="100" style="object-fit:cover;" />',
                self.profile_photo.url
            )
        return "No Photo"

    photo_preview.short_description = 'Photo Preview'

    def __str__(self):
        return self.name


# =========================
# PRODUCT MANAGEMENT
# =========================

class Product(models.Model):

    name = models.CharField(max_length=100)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0.00
    )

    image = models.ImageField(
        upload_to='products/',
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name


# =========================
# DEPARTMENT MANAGEMENT
# =========================

class Department(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# =========================
# EMPLOYEE MANAGEMENT
# =========================

class Employee(models.Model):

    name = models.CharField(max_length=100)

    email = models.EmailField(
        blank=True,
        null=True
    )

    age = models.IntegerField(
        blank=True,
        null=True
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name="employees"
    )

    resume = models.FileField(
        upload_to="resume/",
        blank=True,
        null=True
    )

    profile_photo = models.ImageField(
        upload_to="employees/",
        blank=True,
        null=True
    )

    def __str__(self):
        return self.name


# =========================
# ORDER MANAGEMENT
# =========================

class Order(models.Model):

    PAYMENT_CHOICES = [
        ('PENDING', 'Pending'),
        ('SUBMITTED', 'Payment Submitted'),
        ('PAID', 'Paid'),
        ('FAILED', 'Failed'),
    ]

    PAYMENT_METHOD_CHOICES = [
        
        ('CASH', 'manual cash payment'),
    
    ]

    ORDER_CHOICES = [
        ('PLACED', 'Placed'),
        ('CONFIRMED', 'Confirmed'),
        ('PROCESSING', 'Processing'),
        ('SHIPPED', 'Shipped'),
        ('DELIVERED', 'Delivered'),
        ('CANCELLED', 'Cancelled'),
    ]

    customer_name = models.CharField(
        max_length=100
    )

    mobile_number = models.CharField(
        max_length=20
    )

    address = models.TextField()

    whatsapp_consent = models.BooleanField(
        default=False
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default='cash'
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        default='PENDING'
    )

    order_status = models.CharField(
        max_length=20,
        choices=ORDER_CHOICES,
        default='PLACED'
    )

    # =========================
    # MANUAL UPI PAYMENT
    # =========================

    upi_transaction_id = models.CharField(
        max_length=150,
        blank=True,
        null=True
    )

    payment_proof = models.FileField(
        upload_to='payment_proofs/',
        blank=True,
        null=True
    )

    payment_verified = models.BooleanField(
        default=False
    )

    payment_submitted_at = models.DateTimeField(
        blank=True,
        null=True
    )

    payment_verified_at = models.DateTimeField(
        blank=True,
        null=True
    )

    # =========================
    # RAZORPAY DETAILS
    # =========================

    gateway_order_id = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        unique=True
    )

    gateway_payment_id = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    # =========================
    # WHATSAPP DETAILS
    # =========================

    whatsapp_message_id = models.CharField(
        max_length=200,
        blank=True,
        null=True
    )

    whatsapp_sent = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    def __str__(self):
        return f"Order #{self.id} - {self.customer_name}"


# =========================
# ORDER ITEMS
# =========================

class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items'
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        blank=True,
        null=True
    )

    product_name = models.CharField(
        max_length=100
    )

    quantity = models.PositiveIntegerField(
        default=1
    )

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.product_name

    payment_method = models.CharField(
    max_length=20,
    choices=[
        ('CASH', 'Cash'),
    ],
    default='CASH'
)