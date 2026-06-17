"""
Модели данных приложения «Учёт оборудования лаборатории».

Три связанные таблицы:
  * Employee  — работники лаборатории;
  * Equipment — оборудование (основная сущность);
  * Loan      — выдача оборудования работнику.
"""

from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from .utils import cyr_to_lat


class Employee(models.Model):
    """Работник лаборатории (кому выдаётся оборудование)."""

    full_name = models.CharField("ФИО", max_length=150)
    position = models.CharField("Должность", max_length=100)

    class Meta:
        verbose_name = "Работник"
        verbose_name_plural = "Работники"
        ordering = ["full_name"]

    def __str__(self):
        return f"{self.full_name} ({self.position})"

    def get_absolute_url(self):
        return reverse("employee_list")


class Equipment(models.Model):
    """
    Оборудование лаборатории — основная сущность системы.

    Дополнительная функция №1: поле slug формирует человекопонятные URL
    (например, /items/oscilloscope-rigol/). Slug генерируется автоматически
    из наименования (с транслитерацией) и уникален.
    """

    STATUS_IN_USE = "in_use"
    STATUS_REPAIR = "repair"
    STATUS_DECOMMISSIONED = "decommissioned"
    STATUS_CHOICES = [
        (STATUS_IN_USE, "В работе"),
        (STATUS_REPAIR, "Ремонт"),
        (STATUS_DECOMMISSIONED, "Списано"),
    ]

    name = models.CharField("Наименование", max_length=200)
    inventory_number = models.CharField(
        "Инвентарный номер", max_length=50, unique=True
    )
    slug = models.SlugField(
        "ЧПУ-идентификатор (slug)",
        max_length=220,
        unique=True,
        blank=True,
        help_text="Можно оставить пустым — будет сгенерирован автоматически.",
    )
    status = models.CharField(
        "Статус", max_length=20, choices=STATUS_CHOICES, default=STATUS_IN_USE
    )
    last_verification_date = models.DateField(
        "Дата последней поверки", null=True, blank=True
    )

    class Meta:
        verbose_name = "Оборудование"
        verbose_name_plural = "Оборудование"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} (инв. № {self.inventory_number})"

    def get_absolute_url(self):
        return reverse("item_detail", kwargs={"slug": self.slug})

    def _generate_unique_slug(self):
        """
        Построить уникальный slug из наименования.

        Кириллица предварительно транслитерируется в латиницу, после чего
        при необходимости добавляется числовой суффикс для уникальности.
        """
        base = slugify(cyr_to_lat(self.name)) or "equipment"
        slug = base
        counter = 2
        # Исключаем текущую запись из проверки уникальности (важно при update).
        queryset = Equipment.objects.exclude(pk=self.pk)
        while queryset.filter(slug=slug).exists():
            slug = f"{base}-{counter}"
            counter += 1
        return slug

    def save(self, *args, **kwargs):
        # Если slug не задан вручную — генерируем автоматически.
        if not self.slug:
            self.slug = self._generate_unique_slug()
        super().save(*args, **kwargs)


class Loan(models.Model):
    """Факт выдачи оборудования работнику."""

    equipment = models.ForeignKey(
        Equipment,
        on_delete=models.CASCADE,
        related_name="loans",
        verbose_name="Оборудование",
    )
    employee = models.ForeignKey(
        Employee,
        on_delete=models.CASCADE,
        related_name="loans",
        verbose_name="Работник",
    )
    issued_date = models.DateField("Дата выдачи")
    expected_return_date = models.DateField("Предполагаемая дата возврата")
    returned_date = models.DateField("Фактическая дата возврата", null=True, blank=True)

    class Meta:
        verbose_name = "Выдача оборудования"
        verbose_name_plural = "Выдачи оборудования"
        ordering = ["-issued_date"]

    def __str__(self):
        return f"{self.equipment.name} → {self.employee.full_name} ({self.issued_date})"

    def get_absolute_url(self):
        return reverse("loan_list")

    @property
    def is_returned(self):
        """Возвращено ли оборудование."""
        return self.returned_date is not None
