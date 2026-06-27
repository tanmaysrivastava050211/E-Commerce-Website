from django.shortcuts import render, redirect
from django.views import View
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.urls import reverse_lazy
from django.views.generic.edit import FormView
from django.contrib.auth.forms import AuthenticationForm

from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser

class RegisterView(View):
    """
    Handles registration of new customers.
    Logs the user in automatically after successful registration and redirects to home.
    """
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = CustomUserCreationForm()
        return render(request, 'accounts/register.html', {'form': form})

    def post(self, request):
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Log the user in automatically
            login(request, user)
            messages.success(request, f"Welcome to our store, {user.username}! Your account has been created.")
            return redirect('home')
        else:
            messages.error(request, "Registration failed. Please correct the errors below.")
        return render(request, 'accounts/register.html', {'form': form})


class UserLoginView(View):
    """
    Handles user authentication.
    Supports login via username and implements 'remember me' session persistence.
    """
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('home')
        form = AuthenticationForm()
        return render(request, 'accounts/login.html', {'form': form})

    def post(self, request):
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            remember_me = request.POST.get('remember_me')
            
            user = authenticate(username=username, password=password)
            if user is not None:
                # Capture guest session key before login cycles the session key
                guest_session_key = request.session.session_key
                login(request, user)
                
                # Check remember me parameter
                if not remember_me:
                    # Session expires on browser close
                    request.session.set_expiry(0)
                else:
                    # Session expires in 2 weeks (1209600 seconds)
                    request.session.set_expiry(1209600)
                
                messages.success(request, f"Welcome back, {user.username}!")
                
                # Merge guest cart with logged-in user cart
                from cart.utils import merge_carts
                merge_carts(request, user, guest_session_key)
                
                next_url = request.GET.get('next', 'home')
                return redirect(next_url)
        
        # If authentication fails
        messages.error(request, "Invalid username or password. Please try again.")
        return render(request, 'accounts/login.html', {'form': form})


class UserLogoutView(View):
    """
    Handles secure logouts.
    Accepts POST requests only to prevent CSRF logout vulnerabilities.
    """
    def post(self, request):
        if request.user.is_authenticated:
            logout(request)
            messages.success(request, "You have been successfully logged out.")
        return redirect('accounts:login')

    def get(self, request):
        # Redirect GET requests to login page
        return redirect('accounts:login')


class UserProfileView(LoginRequiredMixin, View):
    """
    Displays the user dashboard containing profile information,
    saved delivery addresses, and recent order history.
    """
    def get(self, request):
        # Fetch up to 5 recent orders for this user
        # We handle cases where orders app is not migrated yet safely
        try:
            recent_orders = request.user.orders.all().order_by('-created_at')[:5]
        except AttributeError:
            recent_orders = []

        context = {
            'user': request.user,
            'recent_orders': recent_orders
        }
        return render(request, 'accounts/profile.html', context)


class UserProfileEditView(LoginRequiredMixin, View):
    """
    Allows users to edit their profile settings: email, phone,
    shipping address, and profile picture avatar.
    """
    def get(self, request):
        form = CustomUserChangeForm(instance=request.user)
        return render(request, 'accounts/profile_edit.html', {'form': form})

    def post(self, request):
        form = CustomUserChangeForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile details have been successfully updated.")
            return redirect('accounts:profile')
        else:
            messages.error(request, "Profile update failed. Please review input fields.")
        return render(request, 'accounts/profile_edit.html', {'form': form})
