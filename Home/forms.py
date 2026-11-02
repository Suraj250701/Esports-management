from django import forms
from .models import tour

class ManageTours(forms.ModelForm):
    class Meta:
        model = tour
        fields = ['name', 'townhall', 'format', 'status', 'description', 'prizepool', 'regdate']