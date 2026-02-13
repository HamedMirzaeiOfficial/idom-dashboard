from django.shortcuts import render, redirect
from django.contrib.auth import login as auth_login, logout, authenticate
from django.contrib import messages
from django.views.decorators.csrf import ensure_csrf_cookie
from django.contrib.auth.decorators import login_required
from .models import Company, CompanyUser
from .serializers import CompanyRegistrationSerializer


@ensure_csrf_cookie
def register(request):
    """View for company registration"""
    if request.user.is_authenticated:
        return redirect('/organization/dashboard/')

    if request.method == 'POST':
        if CompanyRegistrationSerializer is None:
            print("[organization/views] Error: CompanyRegistrationSerializer is not defined in serializers.py")
            messages.error(request, 'Registration is temporarily unavailable. Please try again later.')
            return render(request, 'organization/register.html')

        serializer = CompanyRegistrationSerializer(data=request.POST)

        if serializer.is_valid():
            try:
                result = serializer.save()
                user = result['user']
                auth_login(request, user)
                messages.success(request, 'Company registered successfully!')
                return redirect('/organization/dashboard/')
            except Exception as e:
                print(f"[organization/views] Register save error: {e}")
                messages.error(request, 'An error occurred during registration. Please try again.')
        else:
            for field, errors in serializer.errors.items():
                err_list = errors if isinstance(errors, list) else [errors]
                for error in err_list:
                    msg = f"{field}: {error}"
                    print(f"[organization/views] Validation error: {msg}")
                    messages.error(request, msg)

    return render(request, 'organization/register.html')


@ensure_csrf_cookie
def login_view(request):
    """View for company login"""
    if request.user.is_authenticated:
        return redirect('/organization/dashboard/')

    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        password = request.POST.get('password', '')

        if not phone or not password:
            print("[organization/views] Login error: phone or password is empty")
            messages.error(request, 'Please fill in all required fields.')
        else:
            try:
                user = authenticate(request, username=phone, password=password)
            except Exception as e:
                print(f"[organization/views] Login authenticate error: {e}")
                messages.error(request, 'An error occurred during login. Please try again.')
                return render(request, 'organization/login.html')

            if user is not None:
                if user.is_active:
                    try:
                        auth_login(request, user)
                        messages.success(request, 'Login successful!')
                        next_url = request.GET.get('next', '/organization/dashboard/')
                        return redirect(next_url)
                    except Exception as e:
                        print(f"[organization/views] Login session error: {e}")
                        messages.error(request, 'Could not complete login. Please try again.')
                else:
                    print(f"[organization/views] Login rejected: user inactive (username={phone})")
                    messages.error(request, 'User account is disabled.')
            else:
                print(f"[organization/views] Login failed: invalid credentials for phone={phone}")
                messages.error(request, 'Invalid phone number or password.')

    return render(request, 'organization/login.html')


@login_required
def dashboard(request):
    """Dashboard for logged in company users"""
    company = None
    try:
        if hasattr(request.user, 'owned_company'):
            company = request.user.owned_company.company
        else:
            company_user = CompanyUser.objects.filter(user=request.user, is_active=True).first()
            if company_user:
                company = company_user.company
    except Exception as e:
        print(f"[organization/views] Dashboard error loading company: {e}")

    context = {
        'user': request.user,
        'company': company
    }
    return render(request, 'organization/dashboard.html', context)


def company_logout(request):
    """Logout view for company users"""
    try:
        logout(request)
    except Exception as e:
        print(f"[organization/views] Logout error: {e}")
    return redirect('/organization/login/')
