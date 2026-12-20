DJANGO PAYROLL EXCEL MAPPING FIX
================================

This is a targeted code patch for the existing Django payroll project. It does
not change the original Excel workbook.

FILES TO COPY
-------------
Copy the contents of this patch into the root of your existing Django project,
overwriting files when prompted. The folder structure is preserved:

- payroll/views.py
- payroll/models.py
- payroll/excel_import.py              (new)
- payroll/management/commands/import_salaries.py
- payroll/migrations/0002_payroll_source_totals.py (new)

APPLY THE PATCH
---------------
1. Make a copy of your current project folder before replacing code files.
2. Extract this ZIP into the project folder (the folder containing manage.py).
3. Activate your virtual environment.
4. Run:

   python manage.py migrate

5. Restart the development server:

   python manage.py runserver

6. Open Import Excel and upload the ORIGINAL salaries.xlsx workbook for
   November 2026. Do not use the rearranged november_payroll_import.xlsx or
   november_payroll_system_ready.xlsx files.

WHAT THIS FIXES
---------------
- Reads columns by their Excel headings, not hard-coded column positions.
- Correctly distinguishes the employee NSSF number from the NSSF deduction.
- Correctly maps SHA, PAYE, housing levy, advances, NITA and unpaid clothes.
- Imports the source NET PAY and TOTAL PAY values so payslips match the Excel
  totals exactly where those values are supplied.
- Gives missing/duplicate employee IDs deterministic temporary references,
  instead of allowing one employee row to overwrite another.
- Removes old November payroll rows created with TEMP-NOV26-ROW- temporary IDs
  when the November workbook is re-imported, avoiding stale duplicate slips.

IMPORTANT
---------
The source workbook contains missing/duplicate ID numbers. Such rows receive
IMPORT-... temporary IDs. Review and replace those with verified IDs in Admin.
The workbook also contains source figures that may not mathematically reconcile
(e.g. a row whose NET PAY is zero while TOTAL PAY is 65,000). The payslip keeps
the source workbook's displayed net and total values rather than silently
recalculating them. Verify unusual source entries before payment.
