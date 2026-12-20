from django import forms
from .models import Employee, Payroll
class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = '__all__'
class PayrollForm(forms.ModelForm):
    class Meta:
        model = Payroll
        fields = '__all__'
        widgets = {'period': forms.DateInput(attrs={'type':'date'})}
    def clean_period(self):
        value = self.cleaned_data['period']
        if value.day != 1:
            raise forms.ValidationError('Select the first day of the month.')
        return value

class ImportForm(forms.Form):
    period = forms.DateField(label='Payroll month', input_formats=['%Y-%m'],
        widget=forms.DateInput(format='%Y-%m', attrs={'type': 'month'}))
    file = forms.FileField(label='Salary Excel file (.xlsx)')
    def clean_file(self):
        f = self.cleaned_data['file']
        if not f.name.lower().endswith('.xlsx') or f.size > 10 * 1024 * 1024:
            raise forms.ValidationError('Upload an .xlsx file up to 10 MB.')
        return f
