from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.db import models
from django.utils import timezone


ten_digit_validator = RegexValidator(
    regex=r"^\d{10}$",
    message="Contact number must be exactly 10 digits.",
)


def validate_not_future_date(value):
    if value > timezone.localdate():
        raise ValidationError("Established date cannot be in the future.")


class Department(models.Model):
    department_name = models.CharField(max_length=100, unique=True)
    department_code = models.CharField(max_length=10, unique=True)
    description = models.TextField(blank=True)
    hod_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    contact_number = models.CharField(max_length=10, validators=[ten_digit_validator])
    established_date = models.DateField(validators=[validate_not_future_date])
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["department_name"]

    def clean(self):
        if self.department_name is not None:
            self.department_name = self.department_name.strip()
        if self.department_code is not None:
            self.department_code = self.department_code.strip().upper()
        if self.hod_name is not None:
            self.hod_name = self.hod_name.strip()
        if self.email is not None:
            self.email = self.email.strip()

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.department_code} - {self.department_name}"
