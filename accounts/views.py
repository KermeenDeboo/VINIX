
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode, urlsafe_base64_decode
from django.utils.encoding import force_bytes, force_str
from django.urls import reverse


# Homepage
def home(request):
    return render(request, 'accounts/home.html')


# User Registration with Email Verification
def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        if not username or not email or not password:
            messages.error(request, 'All fields are required.')

        elif password != confirm_password:
            messages.error(request, 'Passwords do not match.')

        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')

        elif User.objects.filter(email__iexact=email).exists():
            messages.error(request, 'Email already registered.')

        else:
            try:
                validate_password(password)

                user = User.objects.create_user(
                    username=username,
                    email=email,
                    password=password,
                    is_active=False
                )

                uid = urlsafe_base64_encode(force_bytes(user.pk))
                token = default_token_generator.make_token(user)

                verification_path = reverse(
                    'verify_email',
                    kwargs={
                        'uidb64': uid,
                        'token': token
                    }
                )

                verification_link = request.build_absolute_uri(
                    verification_path
                )

                send_mail(
                    subject='Verify Your Secure Login System Account',
                    message=(
                        f'Hello {username},\n\n'
                        'Thank you for registering.\n\n'
                        'Please verify your email address by clicking '
                        'the link below:\n\n'
                        f'{verification_link}\n\n'
                        'This verification link expires after 3 days.\n\n'
                        'If you did not create this account, '
                        'please ignore this email.'
                    ),
                    from_email=None,
                    recipient_list=[email],
                    fail_silently=False,
                )

                messages.success(
                    request,
                    'Registration successful! Please check your email '
                    'and click the verification link to activate your account.'
                )

                return redirect('login')

            except ValidationError as errors:
                for error in errors:
                    messages.error(request, error)

            except Exception:
                if 'user' in locals():
                    user.delete()

                messages.error(
                    request,
                    'Unable to complete registration or send verification '
                    'email. Please try again later.'
                )

    return render(request, 'accounts/register.html')


# Email Verification
def verify_email_view(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)

    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):

        if not user.is_active:
            user.is_active = True
            user.save(update_fields=['is_active'])

            messages.success(
                request,
                'Email verified successfully! Your account is now active. '
                'You can log in.'
            )
        else:
            messages.info(
                request,
                'Your email address has already been verified.'
            )

        return redirect('login')

    messages.error(
        request,
        'This verification link is invalid or has expired.'
    )

    return redirect('login')


# User Login
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)

            messages.success(
                request,
                'Login successful!'
            )

            return redirect('dashboard')

        messages.error(
            request,
            'Invalid username or password. If you just registered, '
            'verify your email first.'
        )

    return render(request, 'accounts/login.html')


# Protected User Dashboard
@login_required
def dashboard_view(request):
    return render(request, 'accounts/dashboard.html')


# User Logout
def logout_view(request):
    if request.method == 'POST':
        logout(request)

        messages.success(
            request,
            'You have been logged out successfully.'
        )

        return redirect('login')

    return redirect('dashboard')
