from django import forms
from django.contrib.auth.forms import UserCreationForm

from accounts.models import AppUser, Profile
from common.images import clean_photo


class RegisterForm(UserCreationForm):
    class Meta:
        model = AppUser
        fields = ['username', 'email']
        labels = {
            'username': 'Потребителско име',
            'email': 'Имейл',
        }
        help_texts = {
            'username': 'Само букви, цифри и @/./+/-/_.',
        }
        widgets = {
            'username': forms.TextInput(attrs={'placeholder': 'напр. ivan_petrov'}),
            'email': forms.EmailInput(attrs={'placeholder': 'name@example.com'}),
        }


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = Profile
        exclude = ['user', 'specialties', 'last_seen']
        labels = {
            'first_name': 'Име',
            'last_name': 'Фамилия',
            'phone': 'Телефон',
            'city': 'Град',
            'picture': 'Снимка',
        }
        widgets = {
            'phone': forms.TextInput(attrs={'placeholder': '+359888123456'}),
            'city': forms.TextInput(attrs={'placeholder': 'напр. София'}),
        }

    def clean_picture(self):
        return clean_photo(self.cleaned_data['picture'])
