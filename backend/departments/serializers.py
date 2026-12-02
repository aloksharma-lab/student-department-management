from decimal import Decimal
from django.core.validators import RegexValidator
from django.utils import timezone
from rest_framework import serializers

from .models import Department


class DepartmentSerializer(serializers.ModelSerializer):
    student_count = serializers.IntegerField(read_only=True)
    contact_number = serializers.CharField(
        max_length=10,
        validators=[
            RegexValidator(
                regex=r"^\d{10}$",
                message="Contact number must be exactly 10 digits.",
            )
        ],
    )

    class Meta:
        model = Department
        fields = [
            "id",
            "department_name",
            "department_code",
            "description",
            "hod_name",
            "email",
            "contact_number",
            "established_date",
            "is_active",
            "student_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "student_count", "created_at", "updated_at"]

    def validate_department_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Department name is required.")
        qs = Department.objects.filter(department_name__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A department with this name already exists.")
        return cleaned

    def validate_department_code(self, value):
        cleaned = value.strip().upper()
        if not cleaned:
            raise serializers.ValidationError("Department code is required.")
        qs = Department.objects.filter(department_code__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A department with this code already exists.")
        return cleaned

    def validate_hod_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("HOD name is required.")
        return cleaned

    def validate_email(self, value):
        cleaned = value.strip()
        qs = Department.objects.filter(email__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A department with this email already exists.")
        return cleaned

    def validate_established_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Established date cannot be in the future.")
        return value
