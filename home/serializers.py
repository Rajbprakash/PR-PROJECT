from rest_framework import serializers
from django.contrib.auth import get_user_model

from .models import (
    Student,
    Employee,
    Department,
    Product,
    Order,
    OrderItem
)

User = get_user_model()


# =========================
# STUDENT SERIALIZER
# =========================

class StudentSerializer(serializers.ModelSerializer):

    photo_preview = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = '__all__'

    def get_photo_preview(self, obj):
        if obj.profile_photo:
            request = self.context.get('request')

            if request:
                return request.build_absolute_uri(
                    obj.profile_photo.url
                )

            return obj.profile_photo.url

        return None


# =========================
# EMPLOYEE SERIALIZER
# =========================

class EmployeeSerializer(serializers.ModelSerializer):

    department_name = serializers.CharField(
        source='department.name',
        read_only=True
    )

    photo_preview = serializers.SerializerMethodField()

    class Meta:
        model = Employee
        fields = '__all__'

    def get_photo_preview(self, obj):
        if obj.profile_photo:
            request = self.context.get('request')

            if request:
                return request.build_absolute_uri(
                    obj.profile_photo.url
                )

            return obj.profile_photo.url

        return None


# =========================
# DEPARTMENT SERIALIZER
# =========================

class DepartmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Department
        fields = '__all__'


# =========================
# PRODUCT SERIALIZER
# =========================

class ProductSerializer(serializers.ModelSerializer):

    class Meta:
        model = Product

        fields = [
            'id',
            'name',
            'price',
            'image'
        ]

        read_only_fields = ['id']


# =========================
# REGISTER SERIALIZER
# =========================

class RegisterSerializer(serializers.ModelSerializer):

    password = serializers.CharField(
        write_only=True,
        min_length=6
    )

    class Meta:
        model = User

        fields = [
            'id',
            'username',
            'email',
            'password'
        ]

        read_only_fields = ['id']

    def create(self, validated_data):
        return User.objects.create_user(
            **validated_data
        )


# =========================
# ORDER ITEM SERIALIZER
# =========================

class OrderItemSerializer(serializers.ModelSerializer):

    class Meta:
        model = OrderItem

        fields = [
            'id',
            'product',
            'product_name',
            'quantity',
            'price',
            'subtotal'
        ]

        read_only_fields = fields


# =========================
# ORDER SERIALIZER
# =========================

class OrderSerializer(serializers.ModelSerializer):

    items = OrderItemSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Order

        fields = [
            'id',
            'customer_name',
            'mobile_number',
            'address',
            'total_amount',
            'payment_method',
            'payment_status',
            'upi_transaction_id',
            'payment_proof',
            'payment_verified',
            'payment_submitted_at',
            'payment_verified_at',
            'order_status',
            'items',
            'created_at'
            
        ]

        read_only_fields = fields


# =========================
# CHECKOUT ITEM SERIALIZER
# =========================

class CheckoutItemSerializer(serializers.Serializer):

    product_id = serializers.IntegerField(
        min_value=1
    )

    quantity = serializers.IntegerField(
        min_value=1,
        max_value=100
    )


# =========================
# CHECKOUT SERIALIZER
# =========================

class CheckoutSerializer(serializers.Serializer):

    customer_name = serializers.CharField(
        max_length=100
    )

    mobile_number = serializers.CharField(
        max_length=20
    )

    address = serializers.CharField()

    whatsapp_consent = serializers.BooleanField(
        default=False
    )

    items = CheckoutItemSerializer(
        many=True,
        allow_empty=False
    )


# =========================
# MANUAL UPI PAYMENT
# =========================

class ManualPaymentSerializer(serializers.Serializer):

    upi_transaction_id = serializers.CharField(
        max_length=150
    )

    payment_proof = serializers.FileField(
        required=False,
        allow_null=True
    )


# =========================
# PAYMENT VERIFICATION
# =========================

class PaymentVerificationSerializer(serializers.Serializer):

    order_id = serializers.IntegerField()

    upi_transaction_id = serializers.CharField(
        max_length=150
    )


# =========================
# LOGIN SERIALIZER
# =========================

class LoginSerializer(serializers.Serializer):

    username = serializers.CharField()

    password = serializers.CharField(
        write_only=True
    )