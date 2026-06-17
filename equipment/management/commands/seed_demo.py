"""
Management-команда для наполнения базы демонстрационными данными.

Запуск:  python manage.py seed_demo

Удобно для показа преподавателю: создаёт несколько работников,
единиц оборудования и записей о выдаче.
"""

from datetime import date, timedelta

from django.core.management.base import BaseCommand

from equipment.models import Employee, Equipment, Loan


class Command(BaseCommand):
    help = "Наполнить базу демонстрационными данными"

    def handle(self, *args, **options):
        # Чтобы команду можно было запускать повторно без дублей —
        # очищаем прежние демо-данные.
        Loan.objects.all().delete()
        Equipment.objects.all().delete()
        Employee.objects.all().delete()

        employees = [
            Employee.objects.create(full_name="Иванов Иван Иванович", position="Инженер"),
            Employee.objects.create(full_name="Петрова Анна Сергеевна", position="Лаборант"),
            Employee.objects.create(full_name="Сидоров Пётр Алексеевич", position="Заведующий лабораторией"),
        ]

        today = date.today()
        equipment = [
            Equipment.objects.create(
                name="Осциллограф Rigol DS1054Z",
                inventory_number="INV-0001",
                status=Equipment.STATUS_IN_USE,
                last_verification_date=today - timedelta(days=120),
            ),
            Equipment.objects.create(
                name="Мультиметр Fluke 87V",
                inventory_number="INV-0002",
                status=Equipment.STATUS_IN_USE,
                last_verification_date=today - timedelta(days=30),
            ),
            Equipment.objects.create(
                name="Паяльная станция",
                inventory_number="INV-0003",
                status=Equipment.STATUS_REPAIR,
                last_verification_date=today - timedelta(days=400),
            ),
            Equipment.objects.create(
                name="Генератор сигналов",
                inventory_number="INV-0004",
                status=Equipment.STATUS_DECOMMISSIONED,
                last_verification_date=today - timedelta(days=700),
            ),
        ]

        Loan.objects.create(
            equipment=equipment[0],
            employee=employees[0],
            issued_date=today - timedelta(days=5),
            expected_return_date=today + timedelta(days=5),
        )
        Loan.objects.create(
            equipment=equipment[1],
            employee=employees[1],
            issued_date=today - timedelta(days=20),
            expected_return_date=today - timedelta(days=6),
            returned_date=today - timedelta(days=7),
        )

        self.stdout.write(self.style.SUCCESS(
            f"Готово: {Employee.objects.count()} работников, "
            f"{Equipment.objects.count()} ед. оборудования, "
            f"{Loan.objects.count()} выдач."
        ))
