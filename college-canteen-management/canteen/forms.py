from django import forms
from django.contrib.auth.forms import AuthenticationForm
from .models import UserProfile

class CanteenLoginForm(AuthenticationForm):
    def clean(self):
        cleaned_data = super().clean()
        user = self.get_user()
        if user and not UserProfile.objects.filter(user=user).exists():
            raise forms.ValidationError(
                "This account is not registered for the canteen. "
                "Please create an account first."
            )
        return cleaned_data
