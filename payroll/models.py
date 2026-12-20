from django.db import models
from decimal import Decimal, ROUND_HALF_UP

def money(x):
    return x.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

class Employee(models.Model):
    name = models.CharField(max_length=150)
    id_number = models.CharField(max_length=40, unique=True)
    kra_pin = models.CharField(max_length=40, blank=True)
    nssf_number = models.CharField(max_length=40, blank=True)
    sha_number = models.CharField(max_length=60, blank=True)
    def __str__(self):
        return self.name

class Payroll(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.PROTECT)
    period = models.DateField(help_text='Use the first day of the payroll month.')
    salary = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    cashier_shorts = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    unpaid_days = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    paye = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    housing = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    nssf_number = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    sha_number = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    nssf_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    sha_deduction = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    advance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    nita = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    clothes = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    allowances = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    net_pay_override = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    total_pay_override = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=['employee','period'], name='unique_employee_period')]
    @property
    def daily_rate(self):
        return money(self.salary / Decimal(30))
    @property
    def unpaid_amount(self):
        return money(self.salary / Decimal(30) * self.unpaid_days)
    @property
    def net_pay(self):
        if self.net_pay_override is not None:
            return self.net_pay_override
        return money(self.salary-self.cashier_shorts-self.unpaid_amount-self.paye-self.housing-self.nssf-self.sha-self.advance-self.nita-self.clothes)
    @property
    def total_pay(self):
        if self.total_pay_override is not None:
            return self.total_pay_override
        return money(self.net_pay+self.allowances)
    def __str__(self):
        return f'{self.employee} - {self.period:%Y-%m}'
