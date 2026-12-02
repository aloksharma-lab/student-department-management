from decimal import Decimal
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.db.models import Q
from django.utils import timezone

from departments.models import Department


ten_digit_phone_validator = RegexValidator(
    regex=r"^\d{10}$",
    message="Phone number must be exactly 10 digits.",
)


def validate_not_future_birth_date(value):
    if value > timezone.localdate():
        raise ValidationError("Date of birth cannot be in the future.")


def validate_not_future_admission_date(value):
    if value > timezone.localdate():
        raise ValidationError("Admission date cannot be in the future.")


class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"
        OTHER = "Other", "Other"

    class Status(models.TextChoices):
        ACTIVE = "Active", "Active"
        INACTIVE = "Inactive", "Inactive"
        GRADUATED = "Graduated", "Graduated"

    roll_number = models.CharField(max_length=20, unique=True)
    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    email = models.EmailField(unique=True)
    phone_number = models.CharField(max_length=10, validators=[ten_digit_phone_validator])
    date_of_birth = models.DateField(validators=[validate_not_future_birth_date])
    gender = models.CharField(max_length=10, choices=Gender.choices)
    address = models.TextField()
    admission_date = models.DateField(validators=[validate_not_future_admission_date])
    course_name = models.CharField(max_length=100)
    percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[
            MinValueValidator(Decimal("0.00"), message="Percentage must be at least 0."),
            MaxValueValidator(Decimal("100.00"), message="Percentage cannot exceed 100."),
        ],
    )
    student_status = models.CharField(
        max_length=15,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="students",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["roll_number"]
        constraints = [
            models.CheckConstraint(
                condition=Q(percentage__gte=Decimal("0.00")) & Q(percentage__lte=Decimal("100.00")),
                name="student_percentage_between_0_and_100",
            )
        ]

    def clean(self):
        errors = {}

        if self.roll_number is not None:
            self.roll_number = self.roll_number.strip().upper()
        if self.first_name is not None:
            self.first_name = self.first_name.strip()
        if self.last_name is not None:
            self.last_name = self.last_name.strip()
        if self.email is not None:
            self.email = self.email.strip()
        if self.phone_number is not None:
            self.phone_number = self.phone_number.strip()
        if self.address is not None:
            self.address = self.address.strip()
        if self.course_name is not None:
            self.course_name = self.course_name.strip()

        today = timezone.localdate()

        if self.date_of_birth:
            if self.date_of_birth > today:
                errors["date_of_birth"] = "Date of birth cannot be in the future."
            else:
                age = (
                    today.year
                    - self.date_of_birth.year
                    - ((today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day))
                )
                if age < 16:
                    errors["date_of_birth"] = "Student must be at least 16 years old."

        if self.admission_date and self.admission_date > today:
            errors["admission_date"] = "Admission date cannot be in the future."

        if self.percentage is not None and (self.percentage < Decimal("0.00") or self.percentage > Decimal("100.00")):
            errors["percentage"] = "Percentage must be between 0 and 100 inclusive."

        department_changed = True
        if self.pk:
            try:
                previous = Student.objects.get(pk=self.pk)
                department_changed = previous.department_id != self.department_id
            except Student.DoesNotExist:
                department_changed = True

        if department_changed and self.department_id:
            try:
                dept = self.department
            except Department.DoesNotExist:
                dept = None
            if dept is not None and not dept.is_active:
                errors["department"] = (
                    "Students can only be assigned or transferred to an active department."
                )

        if errors:
            raise ValidationError(errors)

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.roll_number} - {self.first_name} {self.last_name}"
