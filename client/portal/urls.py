from django.urls import path

from . import views

urlpatterns = [
    path("", views.dashboard_view, name="dashboard"),
    path("departments/", views.department_list_view, name="department-list"),
    path("departments/new/", views.department_form_view, name="department-create"),
    path("departments/<int:dept_id>/edit/", views.department_form_view, name="department-edit"),
    path("students/", views.student_list_view, name="student-list"),
    path("students/new/", views.student_register_view, name="student-create"),
    path("students/<int:student_id>/", views.student_detail_view, name="student-detail"),
]
