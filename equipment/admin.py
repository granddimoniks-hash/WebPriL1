"""Регистрация моделей в административной панели Django."""

from django.contrib import admin

from .models import Employee, Equipment, Loan


@admin.register(Equipment)
class EquipmentAdmin(admin.ModelAdmin):
    list_display = ("name", "inventory_number", "status", "last_verification_date")
    list_filter = ("status",)
    search_fields = ("name", "inventory_number")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ("full_name", "position")
    search_fields = ("full_name",)


@admin.register(Loan)
class LoanAdmin(admin.ModelAdmin):
    list_display = (
        "equipment",
        "employee",
        "issued_date",
        "expected_return_date",
        "returned_date",
    )
    list_filter = ("issued_date",)
