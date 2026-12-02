from decimal import Decimal
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.utils import timezone
from rest_framework import serializers

from departments.models import Department
from .models import Student


class StudentSerializer(serializers.ModelSerializer):
    department_name = serializers.CharField(source="department.department_name", read_only=True)
    department_code = serializers.CharField(source="department.department_code", read_only=True)
    department_is_active = serializers.BooleanField(source="department.is_active", read_only=True)
    phone_number = serializers.CharField(
        max_length=10,
        validators=[
            RegexValidator(
                regex=r"^\d{10}$",
                message="Phone number must be exactly 10 digits.",
            )
        ],
    )
    percentage = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"), message="Percentage must be at least 0."),
            MaxValueValidator(Decimal("100.00"), message="Percentage cannot exceed 100."),
        ],
    )

    class Meta:
        model = Student
        fields = [
            "id",
            "roll_number",
            "first_name",
            "last_name",
            "email",
            "phone_number",
            "date_of_birth",
            "gender",
            "address",
            "admission_date",
            "course_name",
            "percentage",
            "student_status",
            "department",
            "department_name",
            "department_code",
            "department_is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "department_name",
            "department_code",
            "department_is_active",
            "created_at",
            "updated_at",
        ]

    def validate_roll_number(self, value):
        cleaned = value.strip().upper()
        if not cleaned:
            raise serializers.ValidationError("Roll number is required.")
        qs = Student.objects.filter(roll_number__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A student with this roll number already exists.")
        return cleaned

    def validate_first_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("First name is required.")
        return cleaned

    def validate_last_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Last name is required.")
        return cleaned

    def validate_email(self, value):
        cleaned = value.strip()
        qs = Student.objects.filter(email__iexact=cleaned)
        if self.instance:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise serializers.ValidationError("A student with this email already exists.")
        return cleaned

    def validate_address(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Address is required.")
        return cleaned

    def validate_course_name(self, value):
        cleaned = value.strip()
        if not cleaned:
            raise serializers.ValidationError("Course name is required.")
        return cleaned

    def validate_date_of_birth(self, value):
        today = timezone.localdate()
        if value > today:
            raise serializers.ValidationError("Date of birth cannot be in the future.")
        age = (
            today.year
            - value.year
            - ((today.month, today.day) < (value.month, value.day))
        )
        if age < 16:
            raise serializers.ValidationError("Student must be at least 16 years old.")
        return value

    def validate_admission_date(self, value):
        if value > timezone.localdate():
            raise serializers.ValidationError("Admission date cannot be in the future.")
        return value

    def validate_percentage(self, value):
        if value < Decimal("0.00") or value > Decimal("100.00"):
            raise serializers.ValidationError("Percentage must be between 0 and 100 inclusive.")
        return value

    def validate(self, attrs):
        department = attrs.get("department", getattr(self.instance, "department", None))
        department_changed = (
            self.instance is None
            or ("department" in attrs and attrs["department"] != self.instance.department)
        )
        if department_changed and department is not None and not department.is_active:
            raise serializers.ValidationError(
                {
                    "department": (
                        "Only active departments can be selected for new admissions or student transfers."
                    )
                }
            )
        return attrs
