from django.db.models import Count, Q
from django.db.models.deletion import ProtectedError
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from students.serializers import StudentSerializer
from .models import Department
from .serializers import DepartmentSerializer


class DepartmentViewSet(viewsets.ModelViewSet):
    serializer_class = DepartmentSerializer

    def get_queryset(self):
        queryset = Department.objects.annotate(student_count=Count("students"))

        is_active_param = self.request.query_params.get("is_active")
        if is_active_param is not None:
            normalized = is_active_param.strip().lower()
            if normalized in {"true", "1", "yes"}:
                queryset = queryset.filter(is_active=True)
            elif normalized in {"false", "0", "no"}:
                queryset = queryset.filter(is_active=False)

        search = self.request.query_params.get("search")
        if search and search.strip():
            term = search.strip()
            queryset = queryset.filter(
                Q(department_name__icontains=term) | Q(department_code__icontains=term)
            )

        return queryset.order_by("department_name")

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        try:
            self.perform_destroy(instance)
        except ProtectedError:
            return Response(
                {
                    "detail": "Cannot delete a department that has associated students. Reassign or remove students first."
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=True, methods=["get"], url_path="students")
    def students(self, request, pk=None):
        department = self.get_object()
        student_qs = department.students.select_related("department").order_by("roll_number")
        serializer = StudentSerializer(student_qs, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
