from django.http import HttpResponse
from django.shortcuts import render,redirect
from django.contrib.auth import authenticate,login,logout
from django.contrib.auth.forms import (UserCreationForm,AuthenticationForm)
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from .models import Student
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.generic import TemplateView
from django.core.paginator import Paginator
from rest_framework import viewsets, filters
from .serializers import StudentSerializer, RegisterSerializer
from .models import Student 
from rest_framework.parsers import(MultiPartParser,FormParser,JSONParser)
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.pagination import PageNumberPagination
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import generics, status, serializers
from rest_framework.views import APIView
from rest_framework.authtoken.models import Token
from rest_framework.permissions import IsAuthenticatedOrReadOnly

def home(request):
    return HttpResponse("Welcome to Django")
    return render(request, 'home.html')

def student(request):
    data = Student.objects.all()
    return render(request,'students.html',{'data': data})

# SIGNUP
def signup_view(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return render(request,"signup.html")

        elif password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, "signup.html")

        else:
            try:
                user = User.objects.create_user(
                    username=username,
                    password=password
                )

                login(request, user)

                return redirect("dashboard")

            except Exception:
                messages.error(request, "Signup failed!")

    return render(request, "signup.html")

# LOGIN
def login_view(request):

    if request.method == "POST":

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            return redirect('dashboard')

        else:
            messages.error(request, "Invalid username or password!")

    return render(request, 'login.html')


# DASHBOARD
@login_required
def dashboard(request):
    return render(request, 'dashboard.html')


# LOGOUT
def user_logout(request):

    logout(request)
    return redirect("login")

def student_view(request):
    students = Student.objects.all()
    return render(request,'students.html',{'students':students})  


def home(request):
    messages.success(request, "welcome!")   
    return HttpResponse("Home page working!")

class Homeview(TemplateView):
    template_name = 'home.html'

def student_list(request):
    students = Student.objects.all()

    paginator = Paginator(students, 5)

    page_number = request.GET.get('page')

    students = paginator.get_page(page_number)


    return render(request,'students.html',{'students':students})    


class StudentViewSet(viewsets.ModelViewSet):

    queryset = Student.objects.all().order_by("id")

    serializer_class = StudentSerializer

    permission_classes = [IsAuthenticatedOrReadOnly]

    pagination_class = PageNumberPagination

    filter_backends = [
        filters.SearchFilter,
        DjangoFilterBackend,
        filters.OrderingFilter
    ]

    search_fields = ['name','email']

    filterset_fields = ['age']

    ordering_fields = ['name','age']

    parser_classes = [
        MultiPartParser,FormParser,JSONParser
    ]

    


    @api_view(["GET"])

    def api_root_or_view(request):
        return Response({"status": "ok"})

    permission_classes = [AllowAny]
   

    @api_view(['POST'])
    def register_api(request):

        serializer = RegisterSerializer(
            data=request.data
        )

        if serializer.is_valid():
            serializer.save()
            return Response(
                serializer.data,
                status=201
            )


        return Response(
            serializer.errors,
            status=400
        )
   
       
class RegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class LoginView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

def get(self, request):
    serializer= self.get_serializer()
    return Response(serializer.data)    
        
def post(self, request):
    serializer = self.get_serializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(
    username=serializer.validated_data['username'],
    password=serializer.validated_data['password'],
            )
    if user:
        return Response({"message": "login successful", "username": user.username})
        return Response({"error": "invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)



class LoginAPIView(generics.GenericAPIView):

    serializer_class = LoginSerializer
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():

            username = serializer.validated_data['username']
            password = serializer.validated_data['password']

            user = authenticate(
                username=username,
                password=password
            )

            if user:
                return Response({
                    'message': 'Login Successful',
                    'username': user.username
                }, status=status.HTTP_200_OK)

            return Response({
                'message': 'Invalid Username or Password'
            }, status=status.HTTP_400_BAD_REQUEST)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )


class LogoutAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        Token.objects.filter(user=request.user).delete()

        return Response(
            {"message": "Logout Successfully"},
            status=status.HTTP_200_OK
        )



from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_api(request):

    request.user.auth_token.delete()

    return Response(
        {"message": "Logout Successfully"},
        status=status.HTTP_200_OK
    )

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.authtoken.models import Token

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_api(request):

    Token.objects.filter(user=request.user).delete()

    return Response({
        "message": "Logout Successfully"
    })





from django.http import JsonResponse
from .models import Student, Employee, Department, Product

def dashboard_data(request):

    students_list = []

    for s in Student.objects.all():
        students_list.append({
            "id": s.id,
            "name": s.name,
            "email": s.email,
            "age": s.age,
            "resume": request.build_absolute_uri(s.resume.url) if s.resume else None,
            "profile_photo": request.build_absolute_uri(s.profile_photo.url) if s.profile_photo else None,
        })

    employees_list = []

    for e in Employee.objects.all():
        employees_list.append({
            "id": e.id,
            "name": e.name,
            "email": e.email,
            "age": e.age,
            "department": e.department.name,
            "resume": request.build_absolute_uri(e.resume.url) if e.resume else None,
            "profile_photo": request.build_absolute_uri(e.profile_photo.url) if e.profile_photo else None,
        })

    departments_list = list(
        Department.objects.values("id", "name")
    )

    products_list = []

    for p in Product.objects.all():
        products_list.append({
            "id": p.id,
            "name": p.name,
            "image": request.build_absolute_uri(p.image.url) if p.image else None,
        })

    return JsonResponse({
        "total_students": Student.objects.count(),
        "total_employees": Employee.objects.count(),
        "total_departments": Department.objects.count(),
        "total_products": Product.objects.count(),

        "students": students_list,
        "employees": employees_list,
        "departments": departments_list,
        "products": products_list,
    })

import razorpay

from decimal import Decimal
from django.conf import settings
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny

from .models import Product, Order, OrderItem
from .serializers import ProductSerializer, OrderSerializer,EmployeeSerializer,DepartmentSerializer
from .services.payment_service import get_razorpay_client
from .services.whatsapp_service import send_order_bill


# =========================
# PRODUCT LIST API
# =========================

class ShopProductView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        products = Product.objects.all()

        serializer = ProductSerializer(
            products,
            many=True,
            context={"request": request}
        )

        return Response(serializer.data)


# =========================
# CREATE CHECKOUT
# =========================

class CreateCheckoutView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        customer_name = request.data.get(
            "customer_name", ""
        ).strip()

        mobile_number = request.data.get(
            "mobile_number", ""
        ).strip()

        address = request.data.get(
            "address", ""
        ).strip()

        consent = request.data.get(
            "whatsapp_consent", False
        )

        items = request.data.get("items", [])

        if not customer_name or not mobile_number or not address:
            return Response(
                {"error": "Customer details are required"},
                status=400
            )

        if not items:
            return Response(
                {"error": "Cart is empty"},
                status=400
            )

        # Validate and calculate prices on server
        total = Decimal("0.00")
        validated_items = []

        try:

            for item in items:

                product_id = int(item["product_id"])
                quantity = int(item["quantity"])

                if quantity < 1 or quantity > 100:
                    raise ValueError()

                product = Product.objects.get(
                    id=product_id
                )

                price = product.price
                subtotal = price * quantity

                total += subtotal

                validated_items.append({
                    "product": product,
                    "name": product.name,
                    "quantity": quantity,
                    "price": price,
                    "subtotal": subtotal
                })

        except (ValueError, TypeError, KeyError):
            return Response(
                {"error": "Invalid product or quantity"},
                status=400
            )

        except Product.DoesNotExist:
            return Response(
                {"error": "Product not found"},
                status=404
            )

        if total <= 0:
            return Response(
                {"error": "Invalid order amount"},
                status=400
            )

        client = get_razorpay_client()

        try:

            gateway_order = client.order.create({
                "amount": int(total * 100),
                "currency": "INR",
                "receipt": "prproject_order"
            })

        except Exception:
            return Response(
                {"error": "Payment service unavailable"},
                status=503
            )

        with transaction.atomic():

            order = Order.objects.create(
                customer_name=customer_name,
                mobile_number=mobile_number,
                address=address,
                whatsapp_consent=bool(consent),
                total_amount=total,
                gateway_order_id=gateway_order["id"],
                payment_status="PENDING"
            )

            for item in validated_items:

                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    product_name=item["name"],
                    quantity=item["quantity"],
                    price=item["price"],
                    subtotal=item["subtotal"]
                )

        return Response({
            "order_id": order.id,
            "razorpay_order_id": gateway_order["id"],
            "amount": int(total * 100),
            "currency": "INR",
            "razorpay_key": settings.RAZORPAY_KEY_ID
        })


# =========================
# VERIFY PAYMENT
# =========================

class VerifyPaymentView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        order_id = request.data.get("order_id")
        payment_id = request.data.get(
            "razorpay_payment_id"
        )
        signature = request.data.get(
            "razorpay_signature"
        )

        if not all([order_id, payment_id, signature]):
            return Response(
                {"error": "Payment details missing"},
                status=400
            )

        try:

            order = Order.objects.get(
                id=order_id
            )

        except Order.DoesNotExist:

            return Response(
                {"error": "Order not found"},
                status=404
            )

        if order.payment_verified:
            return Response({
                "message": "Payment already verified",
                "order": OrderSerializer(order).data
            })

        client = get_razorpay_client()

        try:

            client.utility.verify_payment_signature({
                "razorpay_order_id": order.gateway_order_id,
                "razorpay_payment_id": payment_id,
                "razorpay_signature": signature
            })

        except razorpay.errors.SignatureVerificationError:

            return Response(
                {"error": "Payment verification failed"},
                status=400
            )

        # Confirm payment only after signature verification
        with transaction.atomic():

            order = Order.objects.select_for_update().get(
                id=order.id
            )

            if not order.payment_verified:

                order.payment_status = "PAID"
                order.payment_verified = True
                order.order_status = "CONFIRMED"
                order.gateway_payment_id = payment_id

                order.save()

        # WhatsApp bill after verified payment
        try:

            send_order_bill(order)

        except Exception:
            # Payment remains confirmed even if
            # WhatsApp service temporarily fails.
            pass

        return Response({
            "message": "Payment verified successfully",
            "payment_status": order.payment_status,
            "order": OrderSerializer(order).data
        })

class EmployeeViewSet(viewsets.ModelViewSet):
    queryset = Employee.objects.select_related('department').all()
    serializer_class = EmployeeSerializer
    permission_classes = [AllowAny]

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]


class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [AllowAny]

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    from rest_framework import viewsets
from rest_framework.permissions import AllowAny
from rest_framework.parsers import (
    MultiPartParser,
    FormParser,
    JSONParser
)

from .models import Product
from .serializers import ProductSerializer

class ProductViewSet(viewsets.ModelViewSet):

    queryset = Product.objects.all().order_by('id')

    serializer_class = ProductSerializer

    permission_classes = [AllowAny]

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import F
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser
from urllib.parse import quote

from .models import Product, Order, OrderItem


# =================================
# 1. CUSTOMER PRODUCT LIST
# =================================

class ShopProductView(APIView):

    permission_classes = [AllowAny]

    def get(self, request):

        products = Product.objects.all().order_by("id")

        data = []

        for product in products:

            data.append({
                "id": product.id,
                "name": product.name,
                "price": str(product.price),
                "image": (
                    request.build_absolute_uri(product.image.url)
                    if product.image else None
                )
            })

        return Response(data)


# =================================
# 2. CUSTOMER PLACE ORDER
# =================================

class ManualCheckoutView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        customer_name = request.data.get("customer_name")
        mobile_number = request.data.get("mobile_number")
        address = request.data.get("address", "")
        items = request.data.get("items", [])

        if not customer_name or not mobile_number:
            return Response(
                {"error": "Customer name and mobile number required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not isinstance(items, list) or not items:
            return Response(
                {"error": "Please select products"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:

            with transaction.atomic():

                order = Order.objects.create(
                    customer_name=customer_name,
                    mobile_number=mobile_number,
                    address=address,
                    total_amount=0,
                    payment_status="PENDING",
                    order_status="PLACED",
                    payment_verified=False
                )

                total = 0

                for item in items:

                    product_id = item.get("product_id")
                    quantity = int(item.get("quantity", 0))

                    if quantity <= 0:
                        raise ValueError("Invalid quantity")

                    product = get_object_or_404(
                        Product,
                        id=product_id
                    )

                    subtotal = product.price * quantity

                    OrderItem.objects.create(
                        order=order,
                        product=product,
                        product_name=product.name,
                        quantity=quantity,
                        price=product.price,
                        subtotal=subtotal
                    )

                    total += subtotal

                order.total_amount = total
                order.save(update_fields=["total_amount"])

            return Response({
                "message": "Order placed successfully",
                "order_id": order.id,
                "customer_name": order.customer_name,
                "total_amount": str(order.total_amount),
                "payment_method": "MANUAL CASH",
                "payment_status": order.payment_status
            }, status=status.HTTP_201_CREATED)

        except (ValueError, TypeError):
            return Response(
                {"error": "Invalid product quantity"},
                status=status.HTTP_400_BAD_REQUEST
            )


# =================================
# 3. ADMIN CONFIRM MANUAL PAYMENT
# =================================

class ManualPaymentConfirmView(APIView):

    permission_classes = [IsAdminUser]

    def post(self, request, order_id):

        order = get_object_or_404(Order, id=order_id)

        if order.payment_status == "PAID":
            return Response({
                "message": "Payment already received"
            })

        order.payment_status = "PAID"
        order.payment_verified = True
        order.save(update_fields=[
            "payment_status",
            "payment_verified"
        ])

        return Response({
            "message": "Manual payment received successfully",
            "order_id": order.id,
            "payment_status": order.payment_status
        })


# =================================
# 4. NORMAL BILL + WHATSAPP BILL
# =================================

class ManualOrderBillView(APIView):

    permission_classes = [IsAdminUser]

    def get(self, request, order_id):

        order = get_object_or_404(Order, id=order_id)

        items = order.items.all()

        bill = f"""
             SHOP BILL
================================

Bill Number: {order.id}

Customer: {order.customer_name}
Mobile: {order.mobile_number}

--------------------------------
PRODUCT       QTY       AMOUNT
--------------------------------
"""

        product_list = []

        for item in items:

            bill += (
                f"\n{item.product_name}    "
                f"{item.quantity}    "
                f"Rs.{item.subtotal}"
            )

            product_list.append({
                "product": item.product_name,
                "quantity": item.quantity,
                "price": str(item.price),
                "subtotal": str(item.subtotal)
            })

        bill += f"""

--------------------------------
TOTAL: Rs.{order.total_amount}
--------------------------------

Payment: CASH
Status: {order.payment_status}

Thank You! Visit Again.
"""

        # WhatsApp message link

        number = order.mobile_number

        if number.startswith("0"):
            number = number[1:]

        if not number.startswith("91"):
            number = "91" + number

        whatsapp_url = (
            f"https://wa.me/{number}?text={quote(bill)}"
        )

        return Response({
            "order_id": order.id,
            "customer_name": order.customer_name,
            "mobile_number": order.mobile_number,
            "items": product_list,
            "total_amount": str(order.total_amount),
            "payment_status": order.payment_status,
            "bill": bill,
            "whatsapp_url": whatsapp_url
        })
    from django.shortcuts import render, get_object_or_404
from .models import Order


def print_order_bill(request, order_id):

    order = get_object_or_404(Order, id=order_id)

    order_items = order.items.all()

    context = {
        'order': order,
        'order_items': order_items,
        'total_amount': order.total_amount,
    }

    return render(
        request,
        'print_bill.html',
        context
    )