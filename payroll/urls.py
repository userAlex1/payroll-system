from django.urls import path
from . import views
urlpatterns = [path('',views.dashboard,name='dashboard'),path('employee/',views.employee,name='employee'),path('payroll/',views.payroll,name='payroll'),path('payslip/<int:pk>/',views.payslip,name='payslip'),path('export/',views.export,name='export')]
urlpatterns += [path('import-excel/', views.import_excel, name='import_excel')]
