from django import forms
from .models import Signup

class RegPlayer(forms.ModelForm):
    class Meta:
        model = Signup
        fields = ['userid', 'username','email', 'age', 'country', 'contact_number', 'townhall', 'image', 'sign', 'password']

class UpdatePlayer(forms.ModelForm):
    class Meta:
        model = Signup
        fields = ['userid', 'username','email', 'age', 'country', 'contact_number', 'townhall', 'image', 'sign', 'password']
        