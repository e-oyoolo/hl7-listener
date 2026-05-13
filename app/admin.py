from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser, HL7Message


class CustomUserAdmin(UserAdmin):
    add_form = CustomUserCreationForm
    form = CustomUserChangeForm
    model = CustomUser
    list_display = ('email', 'is_staff', 'is_active',)
    list_filter = ('email', 'is_staff', 'is_active',)
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Permissions', {'fields': ('is_staff', 'is_active')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'name', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('email',)
    ordering = ('email',)

class HL7MessageAdmin(admin.ModelAdmin):
    list_display = ('id', "raw_message","message_type","sending_application","sending_facility","message_control_id","processed","error_message","received_at")
    list_filter = ('id', "raw_message","message_type","sending_application","sending_facility","message_control_id","processed","error_message","received_at")
    search_fields = ['id', "raw_message","message_type","sending_application","sending_facility","message_control_id","processed","error_message","received_at"]
    list_per_page = 20

    ordering = ('-received_at',)

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(HL7Message, HL7MessageAdmin)
admin.site.site_header = 'Hl7server'
admin.site.site_title = 'Hl7server'
admin.site.index_title = 'Feature Areas'
