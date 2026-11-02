from django.contrib import admin
from .models import tour

# Register your models here.
class TourAdmin(admin.ModelAdmin):
    list_display = ['name', 'townhall', 'format', 'status', 'description', 'prizepool', 'regdate']
    search_fields = ['name', 'townhall', 'format']
    list_filter = ['townhall', 'format', 'status']
    ordering = ['townhall', 'status', 'format']

admin.site.register(tour, TourAdmin)