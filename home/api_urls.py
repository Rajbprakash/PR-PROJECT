from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import (
    StudentViewSet,
    EmployeeViewSet,
    DepartmentViewSet,
    ProductViewSet,
    RegisterAPIView,
    LoginAPIView,
    LogoutAPIView,
    dashboard_data,
    CreateCheckoutView,
    VerifyPaymentView,
)

router = DefaultRouter()

# Student Management
router.register(
    r'students',
    StudentViewSet,
    basename='student'
)

# Employee Management
router.register(
    r'employees',
    EmployeeViewSet,
    basename='employee'
)

# Department Management
router.register(
    r'departments',
    DepartmentViewSet,
    basename='department'
)

# Product Management
router.register(
    r'products',
    ProductViewSet,
    basename='product'
)

urlpatterns = [

    # CRUD APIs
    path('', include(router.urls)),

    # Authentication APIs
    path('register/', RegisterAPIView.as_view(), name='api_register'),
    path('login/', LoginAPIView.as_view(), name='api_login'),
    path('logout/', LogoutAPIView.as_view(), name='api_logout'),

    # Dashboard API
    path('dashboard/', dashboard_data, name='dashboard_data'),

    # Shopping APIs
    path('checkout/', CreateCheckoutView.as_view(), name='create_checkout'),
    path('verify-payment/', VerifyPaymentView.as_view(), name='verify_payment'),

]