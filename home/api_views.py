from rest_framework import viewsets

from rest_framework.parsers import (
    MultiPartParser,
    FormParser,
    JSONParser
)

from .models import Student, Employee, Department, Product

from .serializers import (
    StudentSerializer,
    EmployeeSerializer,
    DepartmentSerializer,
    ProductSerializer
)


# STUDENT CRUD
class StudentViewSet(viewsets.ModelViewSet):

    queryset = Student.objects.all().order_by('id')
    serializer_class = StudentSerializer

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]


# EMPLOYEE CRUD
class EmployeeViewSet(viewsets.ModelViewSet):

    queryset = Employee.objects.all().order_by('id')
    serializer_class = EmployeeSerializer

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]


# DEPARTMENT CRUD
class DepartmentViewSet(viewsets.ModelViewSet):

    queryset = Department.objects.all().order_by('id')
    serializer_class = DepartmentSerializer

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]


# PRODUCT CRUD
class ProductViewSet(viewsets.ModelViewSet):

    queryset = Product.objects.all().order_by('id')
    serializer_class = ProductSerializer

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]