from django.contrib import admin
from .models import Signup

# Register your models here.

class SignupAdmin(admin.ModelAdmin):
    list_display = ['userid', 'username', 'email', 'age', 'country', 'contact_number', 'townhall', 'image', 'sign']
    search_fields = ['username', 'email', 'country', 'contact_number']
    list_filter = ['country', 'townhall', 'age']
    ordering = ['country', 'userid']

admin.site.register(Signup, SignupAdmin)