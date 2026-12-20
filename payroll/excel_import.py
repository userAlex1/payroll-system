
"""Header-based payroll Excel importer."""

from decimal import Decimal, InvalidOperation
import hashlib
from openpyxl import load_workbook


def _identifier(value):
    if value is None or str(value).strip().upper() in {
        '', 'N/A', 'NA', '-'
    }:
        return ''

    if isinstance(value, float) and value.is_integer():
        return str(int(value))

    return str(value).strip()


def _number(value):
    if value is None or value == '':
        return Decimal('0.00')

    try:
        result = Decimal(str(value).replace(',', '').strip())
    except (InvalidOperation, ValueError):
        raise ValueError(f'Invalid numeric value: {value!r}')

    if not result.is_finite():
        raise ValueError(f'Invalid numeric value: {value!r}')

    return result


def read_payroll_workbook(uploaded_file):

    wb = load_workbook(
        uploaded_file,
        data_only=True,
        read_only=True
    )

    records = []
    warnings = []
    seen_ids = set()

    try:
        for ws in wb.worksheets:

            rows = ws.iter_rows(values_only=True)
            header = None
            header_row_number = None

            # Automatically locate the header row.
            for row_number, row in enumerate(rows, start=1):

                labels = [
                    str(v).strip().upper()
                    if v is not None else ''
                    for v in row
                ]

                if 'ID NO.' in labels and 'SALARY' in labels:
                    header = labels
                    header_row_number = row_number
                    break

            if header is None:
                continue

            def col(label):
                label = label.strip().upper()

                if label not in header:
                    raise ValueError(
                        f'Missing required Excel heading: {label}'
                    )

                return header.index(label)

            # Correct Excel column mapping.
            ix = {
                'name': col('NAME'),
                'id': col('ID NO.'),
                'kra': col('KRA PIN'),
                'nssf_number': col('NSSF NO.'),
                'sha_number': col('SHA NO.'),
                'salary': col('SALARY'),
                'cashier_shorts': col('CASHIER SHORTS'),
                'unpaid_days': col('UNPAID DAYS'),
                'paye': col('PAYE'),
                'housing': col('HOUSING LEVY'),
                'nssf': col('NSSF DEDUCTION'),
                'sha': col('SHA DEDUCTION'),
                'advance': col('SALARY ADVANCE'),
                'nita': col('NITA LEVY'),
                'clothes': col('UNPAID CLOTHES'),
                'net_pay': col('NET PAY (REFERENCE)'),
                'allowances': col('ALLOWANCES'),
                'total_pay': col('TOTAL PAY (REFERENCE)'),
            }

            for row_number, row in enumerate(
                rows, start=header_row_number + 1
            ):

                if len(row) <= max(ix.values()):
                    continue

                name_value = row[ix['name']]
                salary_value = row[ix['salary']]

                if not isinstance(name_value, str):
                    continue

                name = name_value.strip()

                if not name or name.upper() in {
                    'TOTAL', 'TOTALS', 'NAME',
                    'EMPLOYEE NAME', 'GRAND TOTAL'
                }:
                    continue

                if not isinstance(salary_value, (int, float, Decimal)):
                    continue

                original_id = _identifier(row[ix['id']])
                id_number = original_id

                # Handle missing or duplicate employee IDs.
                if not id_number or id_number in seen_ids:

                    reason = (
                        'missing' if not id_number
                        else 'duplicate'
                    )

                    token = hashlib.sha256(
                        f'{name.casefold()}|{row_number}'.encode()
                    ).hexdigest()[:16]

                    id_number = f'IMPORT-{token}'

                    warnings.append(
                        f'{name}: {reason} ID at row {row_number}'
                    )

                seen_ids.add(id_number)

                def val(field):
                    return _number(row[ix[field]])

                records.append({
                    'name': name,
                    'id_number': id_number,
                    'kra_pin': _identifier(row[ix['kra']]),
                    'nssf_number': _identifier(
                        row[ix['nssf_number']]
                    ),
                    'sha_number': _identifier(
                        row[ix['sha_number']]
                    ),

                    'payroll': {
                        'salary': val('salary'),
                        'cashier_shorts': val('cashier_shorts'),
                        'unpaid_days': val('unpaid_days'),
                        'paye': val('paye'),
                        'housing': val('housing'),
                        'nssf_deduction': val('nssf'),
                        'sha_deduction': val('sha'),
                        'advance': val('advance'),
                        'nita': val('nita'),
                        'clothes': val('clothes'),
                        'allowances': val('allowances'),

                        'net_pay_override': (
                            None if row[ix['net_pay']] in (None, '')
                            else val('net_pay')
                        ),

                        'total_pay_override': (
                            None if row[ix['total_pay']] in (None, '')
                            else val('total_pay')
                        ),
                    }
                })

    finally:
        wb.close()

    if not records:
        raise ValueError('No employee payroll records found.')

    return records, warnings
