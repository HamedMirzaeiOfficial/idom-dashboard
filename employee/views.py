from django.shortcuts import render
from django.views.generic import TemplateView   



class EmployeeListView(TemplateView):
    template_name = 'employee/list.html'


class EmployeeAddView(TemplateView):
    template_name = 'employee/add_employee.html'


