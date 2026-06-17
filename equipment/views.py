"""
Представления (views) приложения.

Используются class-based generic views. Для основной сущности Equipment
реализован полный CRUD, а также поиск (с транслитерацией) и фильтрация
по статусу. Для связанных сущностей Employee и Loan также реализован CRUD.
"""

from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import EmployeeForm, EquipmentForm, LoanForm
from .models import Employee, Equipment, Loan
from .utils import translit_search


class HomeView(TemplateView):
    """Главная страница со сводной информацией."""

    template_name = "equipment/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["equipment_count"] = Equipment.objects.count()
        context["employee_count"] = Employee.objects.count()
        # Активные выдачи — те, что ещё не возвращены.
        context["active_loans"] = Loan.objects.filter(returned_date__isnull=True).count()
        context["repair_count"] = Equipment.objects.filter(
            status=Equipment.STATUS_REPAIR
        ).count()
        return context


# --------------------------------------------------------------------------- #
#  Оборудование (основная сущность) — полный CRUD + поиск/фильтрация           #
# --------------------------------------------------------------------------- #


class EquipmentListView(ListView):
    """Список оборудования с поиском и фильтром по статусу."""

    model = Equipment
    template_name = "equipment/item_list.html"
    context_object_name = "items"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()

        # Фильтрация по статусу (GET-параметр ?status=).
        status = self.request.GET.get("status", "").strip()
        if status:
            queryset = queryset.filter(status=status)

        # Поиск по наименованию/инв. номеру с транслитерацией (GET ?q=).
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = translit_search(
                queryset, query, fields=["name", "inventory_number"]
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Передаём текущие значения фильтров, чтобы сохранить их в форме.
        context["query"] = self.request.GET.get("q", "")
        context["current_status"] = self.request.GET.get("status", "")
        context["status_choices"] = Equipment.STATUS_CHOICES
        return context


class EquipmentDetailView(DetailView):
    """Карточка оборудования. Используется slug в URL (ЧПУ)."""

    model = Equipment
    template_name = "equipment/item_detail.html"
    context_object_name = "item"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # История выдач данного оборудования.
        context["loans"] = self.object.loans.select_related("employee")
        return context


class EquipmentCreateView(CreateView):
    """Создание единицы оборудования."""

    model = Equipment
    form_class = EquipmentForm
    template_name = "equipment/item_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Добавить оборудование"
        return context


class EquipmentUpdateView(UpdateView):
    """Редактирование единицы оборудования."""

    model = Equipment
    form_class = EquipmentForm
    template_name = "equipment/item_form.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Редактировать оборудование"
        return context


class EquipmentDeleteView(DeleteView):
    """Удаление единицы оборудования с подтверждением."""

    model = Equipment
    template_name = "equipment/item_confirm_delete.html"
    context_object_name = "item"
    success_url = reverse_lazy("item_list")


# --------------------------------------------------------------------------- #
#  Работники — CRUD                                                            #
# --------------------------------------------------------------------------- #


class EmployeeListView(ListView):
    model = Employee
    template_name = "equipment/employee_list.html"
    context_object_name = "employees"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset()
        # Поиск работника по ФИО с транслитерацией.
        query = self.request.GET.get("q", "").strip()
        if query:
            queryset = translit_search(queryset, query, fields=["full_name"])
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["query"] = self.request.GET.get("q", "")
        return context


class EmployeeCreateView(CreateView):
    model = Employee
    form_class = EmployeeForm
    template_name = "equipment/employee_form.html"
    success_url = reverse_lazy("employee_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Добавить работника"
        return context


class EmployeeUpdateView(UpdateView):
    model = Employee
    form_class = EmployeeForm
    template_name = "equipment/employee_form.html"
    success_url = reverse_lazy("employee_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Редактировать работника"
        return context


class EmployeeDeleteView(DeleteView):
    model = Employee
    template_name = "equipment/employee_confirm_delete.html"
    context_object_name = "employee"
    success_url = reverse_lazy("employee_list")


# --------------------------------------------------------------------------- #
#  Выдача оборудования — CRUD                                                  #
# --------------------------------------------------------------------------- #


class LoanListView(ListView):
    model = Loan
    template_name = "equipment/loan_list.html"
    context_object_name = "loans"
    paginate_by = 10

    def get_queryset(self):
        queryset = super().get_queryset().select_related("equipment", "employee")
        # Фильтр по состоянию выдачи: active (не возвращено) / returned.
        state = self.request.GET.get("state", "").strip()
        if state == "active":
            queryset = queryset.filter(returned_date__isnull=True)
        elif state == "returned":
            queryset = queryset.filter(returned_date__isnull=False)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["current_state"] = self.request.GET.get("state", "")
        return context


class LoanCreateView(CreateView):
    model = Loan
    form_class = LoanForm
    template_name = "equipment/loan_form.html"
    success_url = reverse_lazy("loan_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Оформить выдачу"
        return context


class LoanUpdateView(UpdateView):
    model = Loan
    form_class = LoanForm
    template_name = "equipment/loan_form.html"
    success_url = reverse_lazy("loan_list")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Редактировать выдачу"
        return context


class LoanDeleteView(DeleteView):
    model = Loan
    template_name = "equipment/loan_confirm_delete.html"
    context_object_name = "loan"
    success_url = reverse_lazy("loan_list")
