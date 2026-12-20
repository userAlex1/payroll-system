# Django Payroll System

Local payroll dashboard, employee registration, manual payroll entry, printable payslips, Excel export and original spreadsheet import.

## Windows CMD
Extract the ZIP and open CMD in the folder containing manage.py.

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000/ and sign in with the superuser credentials.

## Import your original workbook
Copy salaries.xlsx into the project folder, then run (change year/month as appropriate):

```
python manage.py import_salaries salaries.xlsx --period 2026-11
```

The importer expects the original 26-column layout (name in A, ID in B, salary in G, cashier shorts in H, unpaid days in J, deductions in P:V, allowances in Y). It reads cached values, not formulas. Reimporting updates existing employee and payroll records for that month. Back up db.sqlite3 before reimporting. Check the imported records against the source before paying.

## Calculation
Daily rate = salary / 30. Unpaid amount = salary / 30 * unpaid days (rounded to cents). Net pay = salary minus cashier shorts, unpaid amount and entered deductions. Total pay = net pay + allowances. Statutory deductions are entered manually, not calculated automatically. No statutory rates are assumed.

Use the admin panel to edit or delete records. Dashboard and exports require login. Print a payslip using the browser print dialog, including Save as PDF.

## Security
This is a local development starter, not production-ready. DEBUG is enabled and the fallback secret key is for local use only. Do not expose it to the internet or use real employee data on shared systems without securing access, configuring a strong secret, disabling debug, setting up HTTPS, backups and appropriate permissions. All authenticated users currently have access to payroll; use only trusted accounts.

## Browser Excel import
Log in and open Import Excel in the navigation. Choose the payroll month and upload an .xlsx workbook using the original 26-column layout. The import creates employees and updates payroll for the selected month in one transaction. Duplicate IDs or conflicting employee names stop the import; correct the source first. Missing IDs receive a generated NO-ID reference based on name. Deductions are imported as entered, not calculated using statutory rates. Formula cells require saved cached values in Excel. Back up the database before importing. This is a local development starter; review the import and verify totals before paying employees.
