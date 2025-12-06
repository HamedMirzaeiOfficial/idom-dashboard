# -*- encoding: utf-8 -*-
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User
from .utils import COUNTRY_CHOICES
from django.contrib.auth.forms import UserChangeForm


class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(
            attrs={
                "placeholder": "Username",
                "class": "form-control"
            }
        ))
    password = forms.CharField(
        widget=forms.PasswordInput(
            attrs={
                "placeholder": "Password",
                "class": "form-control"
            }
        ))


class SignUpForm(forms.ModelForm):
    country = forms.ChoiceField(choices=COUNTRY_CHOICES, required=True, widget=forms.Select(attrs={
        'class': 'form-control custom-input-signup'
    }))
    dial_code = forms.CharField(required=False, widget=forms.HiddenInput())
    national_number = forms.CharField(required=False, widget=forms.HiddenInput())
    password1 = forms.CharField(label='Password', required=True, widget=forms.PasswordInput(attrs={
        'class': 'form-control custom-input-signup', 'placeholder': 'Enter password'
    }))
    password2 = forms.CharField(label='Confirm Password', required=True, widget=forms.PasswordInput(attrs={
        'class': 'form-control custom-input-signup', 'placeholder': 'Re-enter password'
    }))

    class Meta:
        model = User
        fields = (
            'full_name',
            'business_email',
            'phone',
            'company_name',
            'role',
            'country',
        )
        labels = {
            'full_name': 'Full Name',
            'business_email': 'Business Email',
            'phone': 'Phone Number',
            'company_name': 'Company Name',
            'role': 'Your Role',
            'country': 'Country',
        }
        widgets = {
            'full_name': forms.TextInput(attrs={
                'placeholder': 'John Doe',
                'class': 'form-control custom-input-signup'
            }),
            'business_email': forms.EmailInput(attrs={
                'placeholder': 'john@company.com',
                'class': 'form-control custom-input-signup'
            }),
            'phone': forms.TextInput(attrs={
                'placeholder': '+1 (555) 123-4567',
                'class': 'form-control custom-input-signup'
            }),
            'company_name': forms.TextInput(attrs={
                'placeholder': 'Acme Inc.',
                'class': 'form-control custom-input-signup'
            }),
            'role': forms.Select(attrs={
                'class': 'form-control custom-input-signup'
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Default country (will also be set on client-side once options load)
        self.fields['country'].initial = 'United States'
        # Make all fields required
        self.fields['full_name'].required = True
        self.fields['business_email'].required = True
        # phone will be composed in clean(); avoid per-field 'required' error
        self.fields['phone'].required = False
        self.fields['company_name'].required = True
        self.fields['role'].required = True
        self.fields['country'].required = True

    def clean_phone(self):
        # Keep light normalization here only if user provided phone directly
        phone = (self.cleaned_data.get('phone') or '').strip()
        if not phone:
            return phone
        phone = phone.replace(' ', '').replace('-', '')
        if phone and not phone.startswith('+'):
            phone = '+' + phone
        return phone

    def clean(self):
        cleaned = super().clean()
        p1 = cleaned.get('password1')
        p2 = cleaned.get('password2')
        if p1 and p2 and p1 != p2:
            self.add_error('password2', 'Passwords do not match.')
        # Build phone from dial_code + national_number if phone is missing
        phone = (cleaned.get('phone') or '').strip()
        # Try cleaned first, then raw POST fallbacks to be resilient to JS not running
        dial = (cleaned.get('dial_code') or self.data.get('dial_code') or self.data.get('dialInput') or '').strip()
        national = (cleaned.get('national_number') or self.data.get('national_number') or self.data.get('localPhone') or '').strip()
        
        if not phone:
            if not dial and not national:
                self.add_error('phone', 'This field is required.')
            else:
                # Normalize dial code
                if dial:
                    dial = dial.replace(' ', '').replace('-', '')
                    if not dial.startswith('+'):
                        dial = '+' + ''.join(ch for ch in dial if ch.isdigit())
                    else:
                        dial = '+' + ''.join(ch for ch in dial[1:] if ch.isdigit())
                else:
                    dial = '+'
                
                # Normalize national number (remove all non-digits)
                national = ''.join(ch for ch in national if ch.isdigit())
                
                if national:
                    phone = f"{dial}{national}".strip()
                    cleaned['phone'] = phone
                else:
                    self.add_error('phone', 'Please enter the phone number.')

        # Final validation for E.164 length (8-15 digits after +)
        if cleaned.get('phone'):
            phone_val = cleaned['phone']
            digits = ''.join(ch for ch in phone_val if ch.isdigit())
            if not digits or len(digits) < 8 or len(digits) > 15:
                self.add_error('phone', 'Enter a valid international phone number (8-15 digits).')
            else:
                # Store phone without + sign (digits only)
                cleaned['phone'] = digits
        return cleaned

    def save(self, commit=True):
        instance = super().save(commit=False)
        # Persist dial code if provided (store without + sign)
        dial = (self.cleaned_data.get('dial_code') or '').strip()
        if dial:
            dial = dial.replace('+', '').replace(' ', '').replace('-', '')
            dial = ''.join(ch for ch in dial if ch.isdigit())
        instance.phone_dial_code = dial
        # store national part (rest of number without country dial code)
        instance.phone_national_number = (self.cleaned_data.get('national_number') or '').strip()
        # set password
        password = self.cleaned_data.get('password1')
        if password:
            instance.set_password(password)
        if commit:
            instance.save()
            self.save_m2m()
        return instance


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User

        fields = ['first_name', 'last_name', 'email', 'avatar', 'phone']

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'phone']