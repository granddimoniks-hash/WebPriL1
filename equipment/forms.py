"""
Формы приложения (ModelForm для всех сущностей).

Валидация:
  * обязательность ключевых полей задаётся на уровне моделей;
  * уникальность инвентарного номера проверяется ModelForm автоматически;
  * дополнительно проверяется корректность дат выдачи/возврата.
"""

from django import forms

from .models import Employee, Equipment, Loan

# Виджет выбора даты HTML5 (без JavaScript) — нативный календарь браузера.
DATE_WIDGET = forms.DateInput(
    attrs={"type": "date"},
    format="%Y-%m-%d",
)


class EquipmentForm(forms.ModelForm):
    """Форма создания и редактирования оборудования."""

    class Meta:
        model = Equipment
        fields = ["name", "inventory_number", "slug", "status", "last_verification_date"]
        widgets = {
            "last_verification_date": DATE_WIDGET,
        }

    def clean_slug(self):
        """
        Проверить уникальность вручную введённого slug.

        Если пользователь ввёл slug, который уже занят, форма подскажет
        свободные варианты (дополнительная функция №1).
        """
        slug = self.cleaned_data.get("slug")
        if not slug:
            # Пустой slug допустим — он будет сгенерирован в модели.
            return slug
        queryset = Equipment.objects.filter(slug=slug)
        if self.instance.pk:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            # Подбираем свободные варианты с числовым суффиксом.
            suggestions = []
            counter = 2
            while len(suggestions) < 3:
                candidate = f"{slug}-{counter}"
                if not Equipment.objects.filter(slug=candidate).exists():
                    suggestions.append(candidate)
                counter += 1
            raise forms.ValidationError(
                "Такой slug уже занят. Свободные варианты: %(variants)s",
                params={"variants": ", ".join(suggestions)},
            )
        return slug


class EmployeeForm(forms.ModelForm):
    """Форма создания и редактирования работника."""

    class Meta:
        model = Employee
        fields = ["full_name", "position"]


class LoanForm(forms.ModelForm):
    """Форма создания и редактирования выдачи оборудования."""

    class Meta:
        model = Loan
        fields = [
            "equipment",
            "employee",
            "issued_date",
            "expected_return_date",
            "returned_date",
        ]
        widgets = {
            "issued_date": DATE_WIDGET,
            "expected_return_date": DATE_WIDGET,
            "returned_date": DATE_WIDGET,
        }

    def clean(self):
        """Проверить логическую корректность дат."""
        cleaned = super().clean()
        issued = cleaned.get("issued_date")
        expected = cleaned.get("expected_return_date")
        returned = cleaned.get("returned_date")

        if issued and expected and expected < issued:
            self.add_error(
                "expected_return_date",
                "Предполагаемая дата возврата не может быть раньше даты выдачи.",
            )
        if issued and returned and returned < issued:
            self.add_error(
                "returned_date",
                "Дата возврата не может быть раньше даты выдачи.",
            )
        return cleaned
