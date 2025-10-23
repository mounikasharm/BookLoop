from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import OldBook


# ─────────────────────────────────────────
# Custom User Registration Form
# ─────────────────────────────────────────
class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(
        max_length=30,
        label="Username",
        widget=forms.TextInput(attrs={"class": "form-control"}),
        help_text=None,
    )
    email = forms.EmailField(
        label="Email address",
        widget=forms.EmailInput(attrs={"class": "form-control"}),
        required=True,
    )
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )
    password2 = forms.CharField(
        label="Confirm password",
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
    )

    class Meta:
        model = User
        fields = ["username", "email", "password1", "password2"]


# ─────────────────────────────────────────
# Old‑Book Submission Form
# ─────────────────────────────────────────
class OldBookForm(forms.ModelForm):
    class Meta:
        model = OldBook
        fields = ["title", "author", "condition", "image"]
        widgets = {
            "title": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Book title"}
            ),
            "author": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Author (optional)",
                }
            ),
            "condition": forms.Select(attrs={"class": "form-select"}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }
from django import forms
from .models import OldBook


class OldBookForm(forms.ModelForm):
    class Meta:
        model  = OldBook
        fields = ["title", "author", "price", "condition", "image"]

        widgets = {
            "title":     forms.TextInput(attrs={"class": "form-control"}),
            "author":    forms.TextInput(attrs={"class": "form-control"}),
            "price":     forms.NumberInput(attrs={"class": "form-control",
                                                  "step": "0.01", "min": 0}),
            "condition": forms.Select(attrs={"class": "form-select"}),
            "image":     forms.ClearableFileInput(attrs={"class": "form-control"}),
        }
