from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('payroll', '0001_initial')]
    operations = [
        migrations.AddField(
            model_name='payroll',
            name='net_pay_override',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True),
        ),
        migrations.AddField(
            model_name='payroll',
            name='total_pay_override',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True),
        ),
    ]
