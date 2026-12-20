from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(name='Employee', fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('name',models.CharField(max_length=150)),
            ('id_number',models.CharField(max_length=40,unique=True)),
            ('kra_pin',models.CharField(blank=True,max_length=40)),
            ('nssf_number',models.CharField(blank=True,max_length=40)),
            ('sha_number',models.CharField(blank=True,max_length=60)),
        ]),
        migrations.CreateModel(name='Payroll', fields=[
            ('id',models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name='ID')),
            ('period',models.DateField(help_text='Use the first day of the payroll month.')),
            ('salary',models.DecimalField(max_digits=12,decimal_places=2,default=0)),
            ('cashier_shorts',models.DecimalField(max_digits=12,decimal_places=2,default=0)),
            ('unpaid_days',models.DecimalField(max_digits=6,decimal_places=2,default=0)),
            *[(name,models.DecimalField(max_digits=12,decimal_places=2,default=0)) for name in ['paye','housing','nssf','sha','advance','nita','clothes','allowances']],
            ('employee',models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,to='payroll.employee')),
        ], options={'constraints':[models.UniqueConstraint(fields=('employee','period'),name='unique_employee_period')]}),
    ]
