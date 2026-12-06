from django import forms
from django.utils import timezone

from appointments.models import Appointment
from cars.models import Car


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['car', 'preferred_date', 'problem']
        labels = {
            'car': 'Кола',
            'preferred_date': 'Желана дата',
            'problem': 'Описание на проблема',
        }
        widgets = {
            'preferred_date': forms.DateInput(attrs={'type': 'date'}),
            'problem': forms.Textarea(attrs={'rows': 4, 'placeholder': 'напр. Тракане отпред вдясно при неравности'}),
        }

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['car'].queryset = Car.objects.filter(owner=user)

    def clean_preferred_date(self):
        date = self.cleaned_data['preferred_date']
        if date < timezone.localdate():
            raise forms.ValidationError('Датата не може да е в миналото.')
        return date
