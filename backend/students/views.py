from django.db.models import Count, Q
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from departments.models import Department
from .models import Student
from .serializers import StudentSerializer


class StudentViewSet(viewsets.ModelViewSet):
    serializer_class = StudentSerializer

    def get_queryset(self):
        queryset = Student.objects.select_related("department").all()

        department_param = self.request.query_params.get("department")
        if department_param and department_param.strip():
            queryset = queryset.filter(department_id=department_param.strip())

        status_param = self.request.query_params.get("status")
        if status_param and status_param.strip():
            queryset = queryset.filter(student_status__iexact=status_param.strip())

        search_param = self.request.query_params.get("search")
        if search_param and search_param.strip():
            term = search_param.strip()
            queryset = queryset.filter(
                Q(roll_number__icontains=term)
                | Q(first_name__icontains=term)
                | Q(last_name__icontains=term)
            )

        return queryset.order_by("roll_number")


class DashboardSummaryView(APIView):
    def get(self, request):
        departments_qs = Department.objects.annotate(student_count=Count("students")).order_by(
            "department_name"
        )
        students_qs = Student.objects.all()

        department_breakdown = [
            {
                "id": dept.id,
                "department_name": dept.department_name,
                "department_code": dept.department_code,
                "is_active": dept.is_active,
                "student_count": dept.student_count,
            }
            for dept in departments_qs
        ]

        data = {
            "total_departments": departments_qs.count(),
            "active_departments": departments_qs.filter(is_active=True).count(),
            "inactive_departments": departments_qs.filter(is_active=False).count(),
            "total_students": students_qs.count(),
            "active_students": students_qs.filter(student_status=Student.Status.ACTIVE).count(),
            "inactive_students": students_qs.filter(student_status=Student.Status.INACTIVE).count(),
            "graduated_students": students_qs.filter(student_status=Student.Status.GRADUATED).count(),
            "department_student_counts": department_breakdown,
        }
        return Response(data, status=status.HTTP_200_OK)
