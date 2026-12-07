from django import forms

from catalog.models import Operation
from protocols.models import Protocol, ProtocolPart, Recommendation


class ProtocolForm(forms.ModelForm):
    selected_operations = forms.ModelMultipleChoiceField(
        queryset=Operation.objects.select_related('category'),
        widget=forms.CheckboxSelectMultiple,
        label='Извършени дейности',
        error_messages={'required': 'Изберете поне една дейност.'},
    )

    class Meta:
        model = Protocol
        fields = ['date', 'mileage', 'notes']
        labels = {
            'date': 'Дата',
            'mileage': 'Пробег (км)',
            'notes': 'Бележки',
        }
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'mileage': forms.TextInput(attrs={'inputmode': 'numeric'}),
            'notes': forms.Textarea(attrs={'rows': 3, 'placeholder': 'напр. Клиентът е предупреден за износени гуми'}),
        }


class ProtocolEditForm(ProtocolForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['date'].disabled = True
        self.fields['selected_operations'].initial = self.instance.operations.all()


class PartForm(forms.ModelForm):
    class Meta:
        model = ProtocolPart
        fields = ['name', 'quantity', 'unit_price']
        labels = {
            'name': 'Част',
            'quantity': 'Количество',
            'unit_price': 'Единична цена (€)',
        }
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'напр. Маслен филтър'}),
        }


class RecommendationForm(forms.ModelForm):
    class Meta:
        model = Recommendation
        fields = ['operations', 'due_date', 'due_mileage', 'note']
        labels = {
            'operations': 'Дейности',
            'due_date': 'Срок (дата)',
            'due_mileage': 'Срок (пробег, км)',
            'note': 'Бележка',
        }
        help_texts = {
            'due_mileage': 'Километраж, при който да се направи (напр. 157000). Попълнете дата, пробег или и двете.',
        }
        widgets = {
            'operations': forms.CheckboxSelectMultiple,
            'due_date': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'due_mileage': forms.TextInput(attrs={'inputmode': 'numeric', 'placeholder': '157000'}),
            'note': forms.Textarea(attrs={'rows': 3}),
        }


class ProtocolSearchForm(forms.Form):
    SORT_CHOICES = [
        ('-date', 'Най-нови'),
        ('date', 'Най-стари'),
        ('-mileage', 'Най-голям пробег'),
    ]

    query = forms.CharField(
        required=False,
        label='',
        widget=forms.TextInput(attrs={'placeholder': 'Рег. номер'}),
    )

    sort = forms.ChoiceField(
        required=False,
        label='',
        choices=SORT_CHOICES,
    )
