from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from openpyxl import Workbook
from .models import Employee, Payroll
from .forms import EmployeeForm, PayrollForm

@login_required
def dashboard(request):
    rows = Payroll.objects.select_related('employee').order_by('-period','employee__name')
    period = request.GET.get('period','')
    if period:
        rows = rows.filter(period=period) if len(period)==10 and period[4]=='-' and period[7:]=='01' and period.replace('-','').isdigit() else rows.none()
    return render(request,'payroll/dashboard.html',{'rows':rows,'period':period,'employees':Employee.objects.count()})

@login_required
def employee(request):
    form = EmployeeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('dashboard')
    return render(request,'payroll/form.html',{'form':form,'heading':'Register employee'})

@login_required
def payroll(request):
    form = PayrollForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('dashboard')
    return render(request,'payroll/form.html',{'form':form,'heading':'Enter payroll'})

@login_required
def payslip(request,pk):
    return render(request,'payroll/payslip.html',{'p':get_object_or_404(Payroll,pk=pk)})

@login_required
def export(request):
    rows = Payroll.objects.select_related('employee').order_by('period','employee__name')
    period = request.GET.get('period','')
    if period:
        from django.utils.dateparse import parse_date
        try:
            d = parse_date(period)
        except ValueError:
            d = None
        rows = rows.filter(period=d) if d else rows.none()
    wb = Workbook()
    ws = wb.active
    ws.title = 'Payroll'
    ws.append(['Name','ID NO.','KRA PIN','NSSF NO.','SHA NO.','Period','Salary','Cashier shorts','Daily rate','Unpaid days','Unpaid amount','PAYE','Housing levy','NSSF deduction','SHA deduction','Salary advance','NITA levy','Unpaid clothes','Net pay','Allowances','Total pay'])
    for p in rows:
        e=p.employee
        values=[e.name,e.id_number,e.kra_pin,e.nssf_number,e.sha_number,p.period.isoformat(),p.salary,p.cashier_shorts,p.daily_rate,p.unpaid_days,p.unpaid_amount,p.paye,p.housing,p.nssf_deduction,p.sha_deduction,p.advance,p.nita,p.clothes,p.net_pay,p.allowances,p.total_pay]
        ws.append([float(v) if hasattr(v,'as_tuple') else v for v in values])
        for c in ws[ws.max_row][:6]:
            c.data_type='s'
    ws.freeze_panes='G2'
    ws.auto_filter.ref=ws.dimensions
    from openpyxl.utils import get_column_letter
    for i in range(1,22):
        ws.column_dimensions[get_column_letter(i)].width=25
    response=HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition']='attachment; filename="payroll.xlsx"'
    wb.save(response)
    return response

from django.contrib import messages
from django.db import transaction
from django.core.exceptions import ValidationError
from decimal import Decimal, InvalidOperation
from openpyxl import load_workbook
import hashlib
from .forms import ImportForm

@login_required
def import_excel(request):
    from .excel_import import read_payroll_workbook

    form = ImportForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        period = form.cleaned_data['period'].replace(day=1)
        try:
            records, warnings = read_payroll_workbook(form.cleaned_data['file'])
            with transaction.atomic():
                # Remove temporary-ID payroll rows created by the earlier
                # November workbook-preparation workaround, so re-importing
                # the original workbook does not leave duplicate November slips.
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
            messages.success(request, f'Imported {len(records)} employees for {period:%B %Y}.')
            if warnings:
                messages.warning(request, f'{len(warnings)} employee row(s) had missing or duplicate ID numbers and received temporary references. Review these employee records in Admin.')
        except (ValueError, InvalidOperation, OSError, KeyError, TypeError) as exc:
            form.add_error('file', str(exc))
        except Exception as exc:
            form.add_error('file', f'Could not import this workbook: {exc}')
        else:
            return redirect('dashboard')
    return render(request, 'payroll/import.html', {'form': form})
