from django import forms

from cars.models import Car
from common.images import clean_photo


class CarForm(forms.ModelForm):
    class Meta:
        model = Car
        exclude = ['owner', 'created_at']
        labels = {
            'plate': 'Регистрационен номер',
            'make': 'Марка',
            'model': 'Модел',
            'year': 'Година',
            'vin': 'VIN номер',
            'mileage': 'Пробег (км)',
            'photo': 'Снимка',
        }
        help_texts = {
            'plate': 'С латински главни букви, без интервали.',
            'vin': 'По желание. Намира се в талона.',
        }
        widgets = {
            'plate': forms.TextInput(attrs={'placeholder': 'CA1234AB'}),
            'make': forms.TextInput(attrs={'placeholder': 'напр. Volkswagen'}),
            'model': forms.TextInput(attrs={'placeholder': 'напр. Golf'}),
            'year': forms.TextInput(attrs={'inputmode': 'numeric', 'placeholder': '2015'}),
            'mileage': forms.TextInput(attrs={'inputmode': 'numeric', 'placeholder': '150000'}),
        }

    def clean_photo(self):
        return clean_photo(self.cleaned_data['photo'])


class CarEditForm(CarForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['plate'].disabled = True
        self.fields['vin'].disabled = True


class CarSearchForm(forms.Form):
    query = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={'placeholder': 'Търси по номер или марка'}),
    )
