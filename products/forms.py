from .models import ProductComment
from django import forms
from django.contrib.auth.forms import UserChangeForm

class CommentForm(forms.ModelForm):
    rating = forms.ChoiceField(
        choices=[(1, '1 Star'), (2, '2 Stars'), (3, '3 Stars'), (4, '4 Stars'), (5, '5 Stars')],
        label='امتیاز',
        widget=forms.RadioSelect,
    )
    class Meta:
        model = ProductComment
        fields = ['email', 'body', 'rating']  
        

class UpdateCartItemForm(forms.Form):
    quantity = forms.IntegerField(min_value=1, label='تعداد محصول')


class CouponForm(forms.Form):
    code = forms.CharField(label='کد تخفیف', max_length=50)

