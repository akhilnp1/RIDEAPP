from django.contrib import admin
from .models import Driver

@admin.register(Driver)
class DriverAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'is_approved', 'is_online')
    list_filter = ('is_approved', 'is_online')
    search_fields = ('user__phone',)
