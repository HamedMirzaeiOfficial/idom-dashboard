from django import forms
from .models import Order
from .data import states_data


class OrderCheckoutForm(forms.ModelForm):
    state = forms.CharField(max_length=100, label='استان')
    city = forms.CharField(max_length=100, label='شهر')
    street = forms.CharField(max_length=100, label='آدرس خیابان، آپارتمان و ...', required=False)
    postal_code = forms.CharField(max_length=100, label='کد پستی', required=False)
    company_name = forms.CharField(max_length=100, label='نام شرکت', required=False)
    phone_number = forms.CharField(max_length=11, label='شماره تلفن')
    additional = forms.CharField(widget=forms.Textarea(), label='یاداشت سفارش', required=False)
    receive_factor = forms.BooleanField(label='دریافت فاکتور', required=False)
    delivery_option = forms.ChoiceField(choices=Order.DELIVERY_OPTIONS, label='گزینه تحویل')
    latitude = forms.DecimalField(max_digits=20, decimal_places=17,label='عرض جغرافیایی', required=False)
    longitude = forms.DecimalField(max_digits=20, decimal_places=17,label='طول جغرافیایی', required=False)
  
    class Meta: 
        model = Order
        fields = ('first_name', 'last_name')
        

class PaymentInfoForm(forms.Form):
    card_number = forms.CharField(max_length=4, label='۴ رقم اخر شماره کارت')
    addintial = forms.CharField(widget=forms.Textarea, label='توضیحات')
    ref_id = forms.CharField(max_length=100, label='شماره پیگیری')

