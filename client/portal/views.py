import os
from django.shortcuts import render


def _client_context(active_nav, page_title, extra=None):
    ctx = {
        "active_nav": active_nav,
        "page_title": page_title,
        "api_base_url": os.environ.get("API_BASE_URL", "http://127.0.0.1:8000/api"),
    }
    if extra:
        ctx.update(extra)
    return ctx


def dashboard_view(request):
    return render(
        request,
        "portal/dashboard.html",
        _client_context("dashboard", "Dashboard"),
    )


def department_list_view(request):
    return render(
        request,
        "portal/department_list.html",
        _client_context("departments", "Departments"),
    )


def department_form_view(request, dept_id=None):
    is_edit = dept_id is not None
    return render(
        request,
        "portal/department_form.html",
        _client_context(
            "departments",
            "Edit Department" if is_edit else "Add Department",
            {"dept_id": dept_id, "is_edit": is_edit},
        ),
    )


def student_list_view(request):
    return render(
        request,
        "portal/student_list.html",
        _client_context("students", "Students"),
    )


def student_register_view(request):
    return render(
        request,
        "portal/student_register.html",
        _client_context("student-create", "Register Student"),
    )


def student_detail_view(request, student_id):
    return render(
        request,
        "portal/student_detail.html",
        _client_context("students", "Student Profile & Edit", {"student_id": student_id}),
    )
