from django.contrib import admin
from django import forms
from django.utils.html import format_html
from django.conf import settings
from urllib.parse import quote

from .models import (
    Student,
    Department,
    Employee,
    Product,
    Order,
    OrderItem
)


# -------------------------
# STUDENT ADMIN
# -------------------------

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "email",
        "age",
        "resume_link",
        "profile_photo_preview",
    )

    search_fields = ("name", "email")
    list_filter = ("age",)
    ordering = ("name",)

    def resume_link(self, obj):
        if obj.resume:
            return format_html(
                '<a href="{}" target="_blank">View Resume</a>',
                obj.resume.url
            )
        return "No File"

    resume_link.short_description = "Resume"

    def profile_photo_preview(self, obj):
        if obj.profile_photo:
            return format_html(
                '<img src="{}" width="70" height="70" '
                'style="object-fit:cover;border-radius:10px;">',
                obj.profile_photo.url
            )
        return "No Photo"

    profile_photo_preview.short_description = "Photo"


# -------------------------
# DEPARTMENT ADMIN
# -------------------------

admin.site.register(Department)


# -------------------------
# EMPLOYEE ADMIN
# -------------------------

admin.site.register(Employee)


# -------------------------
# PRODUCT ADMIN
# -------------------------

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "name",
        "price",
        "show_image",
    )

    search_fields = ("name",)
    list_filter = ("price",)

    def show_image(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" width="65" height="65" '
                'style="object-fit:cover;">',
                obj.image.url
            )
        return "No Image"

    show_image.short_description = "Product Image"


# -------------------------
# ORDER ITEM FORM
# -------------------------

class OrderItemForm(forms.ModelForm):

    class Meta:
        model = OrderItem
        fields = ("product", "quantity")

    def save(self, commit=True):

        obj = super().save(commit=False)

        if obj.product:
            obj.product_name = obj.product.name
            obj.price = obj.product.price
            obj.subtotal = obj.price * obj.quantity

        if commit:
            obj.save()

        return obj


# -------------------------
# ORDER ITEMS INLINE
# -------------------------

class OrderItemInline(admin.TabularInline):

    model = OrderItem
    form = OrderItemForm

    extra = 1


# -------------------------
# ORDER ADMIN
# -------------------------

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "customer_name",
        "mobile_number",
        "total_amount",
        "payment_method",
        "payment_status",
        "order_status",
        "whatsapp_link",
        "sms_link",
        "created_at",
    )

    list_filter = (
        "payment_method",
        "payment_status",
        "order_status",
        "whatsapp_sent",
    )

    search_fields = (
        "customer_name",
        "mobile_number",
        "upi_transaction_id",
    )

    readonly_fields = (
        "total_amount",
        "created_at",
        "whatsapp_link",
        "sms_link",
        "bill_details",
    )

    inlines = [OrderItemInline]

    actions = ["mark_payment_received"]

    fieldsets = (
        ("Customer Details", {
            "fields": (
                "customer_name",
                "mobile_number",
                "address",
                "whatsapp_consent",
            )
        }),

        ("Order Details", {
            "fields": (
                "total_amount",
                "order_status",
                "created_at",
            )
        }),

        ("Payment Details", {
            "fields": (
                "payment_method",
                "payment_status",
                "upi_transaction_id",
                "payment_verified",
            )
        }),

        ("Bill & Messages", {
            "fields": (
                "bill_details",
                "whatsapp_link",
                "sms_link",
                "whatsapp_sent",
            )
        }),
    )

    # Calculate total after adding products

    def save_related(self, request, form, formsets, change):

        super().save_related(request, form, formsets, change)

        order = form.instance
        total = 0

        for item in order.items.all():

            if item.product:

                item.product_name = item.product.name
                item.price = item.product.price
                item.subtotal = item.price * item.quantity

                item.save()

            total += item.subtotal

        order.total_amount = total
        order.save(update_fields=["total_amount"])

    # Generate bill message

    def get_bill_message(self, obj):

        message = f"""
SHOP BILL

Order ID: {obj.id}

Customer: {obj.customer_name}
Mobile: {obj.mobile_number}

PRODUCT DETAILS
"""

        for item in obj.items.all():

            message += (
                f"\n{item.product_name}"
                f" x {item.quantity}"
                f" = Rs.{item.subtotal}"
            )

        message += f"""

TOTAL AMOUNT: Rs.{obj.total_amount}

Payment Method: {obj.get_payment_method_display()}
Payment Status: {obj.payment_status}

Thank you for shopping!
"""

        return message

    # Bill preview

    def bill_details(self, obj):

        return format_html(
            '<pre style="white-space:pre-wrap;">{}</pre>',
            self.get_bill_message(obj)
        )

    bill_details.short_description = "Bill Preview"

    # WhatsApp message link

    def whatsapp_link(self, obj):

        if not obj.mobile_number:
            return "No Number"

        number = obj.mobile_number

        if number.startswith("0"):
            number = number[1:]

        if not number.startswith("91"):
            number = "91" + number

        message = quote(self.get_bill_message(obj))

        url = f"https://wa.me/{number}?text={message}"

        return format_html(
            '<a href="{}" target="_blank">Send WhatsApp Bill</a>',
            url
        )

    whatsapp_link.short_description = "WhatsApp Bill"

    # Normal SMS link

    def sms_link(self, obj):

        if not obj.mobile_number:
            return "No Number"

        message = quote(self.get_bill_message(obj))

        url = f"sms:{obj.mobile_number}?body={message}"

        return format_html(
            '<a href="{}">Send SMS Bill</a>',
            url
        )

    sms_link.short_description = "SMS Bill"

    # Admin payment confirmation action

    @admin.action(description="Mark selected orders as PAID")
    def mark_payment_received(self, request, queryset):

        updated = queryset.update(
            payment_status="PAID",
            payment_verified=True
        )

        self.message_user(
            request,
            f"{updated} order(s) marked as PAID."
        )


# -------------------------
# ORDER ITEM ADMIN
# -------------------------

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        "order",
        "product_name",
        "quantity",
        "price",
        "subtotal",
    )

    search_fields = ("product_name",)