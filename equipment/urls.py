"""
URLconf приложения «Учёт оборудования лаборатории».

ЧПУ для основной сущности используют slug-идентификаторы
(дополнительная функция №1).
"""

from django.urls import path

from . import views

urlpatterns = [
    # Главная страница.
    path("", views.HomeView.as_view(), name="home"),

    # --- Оборудование (основная сущность) ---
    path("items/", views.EquipmentListView.as_view(), name="item_list"),
    path("items/create/", views.EquipmentCreateView.as_view(), name="item_create"),
    path("items/<slug:slug>/", views.EquipmentDetailView.as_view(), name="item_detail"),
    path(
        "items/<slug:slug>/update/",
        views.EquipmentUpdateView.as_view(),
        name="item_update",
    ),
    path(
        "items/<slug:slug>/delete/",
        views.EquipmentDeleteView.as_view(),
        name="item_delete",
    ),

    # --- Работники ---
    path("employees/", views.EmployeeListView.as_view(), name="employee_list"),
    path(
        "employees/create/",
        views.EmployeeCreateView.as_view(),
        name="employee_create",
    ),
    path(
        "employees/<int:pk>/update/",
        views.EmployeeUpdateView.as_view(),
        name="employee_update",
    ),
    path(
        "employees/<int:pk>/delete/",
        views.EmployeeDeleteView.as_view(),
        name="employee_delete",
    ),

    # --- Выдача оборудования ---
    path("loans/", views.LoanListView.as_view(), name="loan_list"),
    path("loans/create/", views.LoanCreateView.as_view(), name="loan_create"),
    path("loans/<int:pk>/update/", views.LoanUpdateView.as_view(), name="loan_update"),
    path("loans/<int:pk>/delete/", views.LoanDeleteView.as_view(), name="loan_delete"),
]
