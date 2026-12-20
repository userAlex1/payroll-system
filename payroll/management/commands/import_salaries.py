from datetime import date
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from payroll.models import Employee, Payroll
from payroll.excel_import import read_payroll_workbook


class Command(BaseCommand):
    help = 'Import the original salary workbook using its column headings.'

    def add_arguments(self, parser):
        parser.add_argument('file')
        parser.add_argument('--period', required=True, help='YYYY-MM, e.g. 2026-11')

    @transaction.atomic
    def handle(self, *args, **opts):
        try:
            period = date.fromisoformat(opts['period'] + '-01')
        except ValueError:
            raise CommandError('Use --period YYYY-MM')

        try:
            with open(opts['file'], 'rb') as workbook_file:
                records, warnings = read_payroll_workbook(workbook_file)
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise CommandError(str(exc))

        Payroll.objects.filter(
            period=period,
            employee__id_number__startswith='TEMP-NOV26-ROW-',
        ).delete()

        for record in records:
            employee, _ = Employee.objects.update_or_create(
                id_number=record['id_number'],
                defaults={
                    'name': record['name'],
                    'kra_pin': record['kra_pin'],
                    'nssf_number': record['nssf_number'],
                    'sha_number': record['sha_number'],
                },
            )
            Payroll.objects.update_or_create(
                employee=employee,
                period=period,
                defaults=record['payroll'],
            )

        self.stdout.write(self.style.SUCCESS(f'Imported {len(records)} payroll records for {period:%B %Y}.'))
        for warning in warnings:
            self.stdout.write(self.style.WARNING(warning))
