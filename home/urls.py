from django.urls import path, include
from . import views
from rest_framework.routers import DefaultRouter
from .views import StudentViewSet,RegisterAPIView,LoginAPIView, LogoutAPIView
from home.views import dashboard_data

router = DefaultRouter()
router.register(r'students',StudentViewSet, basename='student')

urlpatterns = [
    path('', views.home, name='home'),
    path('home/', views.home, name='home_page'),
    path('students/', views.student, name='student_view'),
    path('students/list/',views.student_list, name='student_list'),
    path('signup/', views.signup_view, name='signup'),
    path('login/', views.login_view, name='login'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('logout/', views.user_logout, name='logout'),
    path('api/', include(router.urls)),
    path('api/register/',RegisterAPIView.as_view()),
    path('api/login/', LoginAPIView.as_view(), name='login'), 
    path('register/',RegisterAPIView.as_view()),
    path('api/logout/', LogoutAPIView.as_view(), name='logout_api'),
    path('api/dashboard/', dashboard_data, name='dashboard_data'),
]

from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),

    path("home/", views.home, name="home_page"),

    path("students/", views.student, name="student_view"),

    path(
        "students/list/",
        views.student_list,
        name="student_list"
    ),

    path(
        "signup/",
        views.signup_view,
        name="signup"
    ),

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "dashboard/",
        views.dashboard,
        name="dashboard"
    ),

    path(
        "logout/",
        views.user_logout,
        name="logout"
    ),
]
from django.urls import path
from .views import (
    ShopProductView,
    ManualCheckoutView,
    ManualPaymentConfirmView,
    ManualOrderBillView
)

urlpatterns += [

    path(
        'shop/products/',
        ShopProductView.as_view(),
        name='shop-products'
    ),

    path(
        'shop/checkout/',
        ManualCheckoutView.as_view(),
        name='manual-checkout'
    ),

    path(
        'shop/payment/<int:order_id>/confirm/',
        ManualPaymentConfirmView.as_view(),
        name='manual-payment-confirm'
    ),

    path(
        'shop/bill/<int:order_id>/',
        ManualOrderBillView.as_view(),
        name='manual-order-bill'
    ),
    path(
    'shop/print-bill/<int:order_id>/',
    views.print_order_bill,
    name='print-order-bill'
),
]