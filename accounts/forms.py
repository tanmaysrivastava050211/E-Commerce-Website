from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import CustomUser

class CustomUserCreationForm(UserCreationForm):
    """Form used to register a new user on the storefront."""
    phone_number = forms.CharField(
        max_length=15, 
        required=False,
        help_text="Provide a phone number for shipping updates (Optional)."
    )

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('username', 'email', 'phone_number')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.phone_number = self.cleaned_data["phone_number"]
        if commit:
            user.save()
        return user


class CustomUserChangeForm(UserChangeForm):
    """Form used to update user details in their profile page."""
    password = None  # Exclude password field from the change form

    class Meta:
        model = CustomUser
        fields = ('email', 'phone_number', 'address', 'profile_picture')
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Enter your full shipping address here...'}),
        }
