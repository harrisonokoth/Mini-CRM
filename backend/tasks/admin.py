from django.contrib import admin
from .models import Company, Contact, Deal, Task, Activity


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'email', 'phone', 'created_at']
    list_filter = ['industry', 'created_at']
    search_fields = ['name', 'email', 'industry']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'phone', 'company', 'position', 'created_at']
    list_filter = ['company', 'created_at']
    search_fields = ['first_name', 'last_name', 'email']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Deal)
class DealAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'amount', 'stage', 'probability', 'expected_close_date', 'created_at']
    list_filter = ['stage', 'created_at']
    search_fields = ['title', 'company__name']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'status', 'priority', 'due_date', 'assigned_to', 'created_at']
    list_filter = ['status', 'priority', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = [
        'title', 'contact', 'activity_type', 'activity_date', 
        'requires_followup', 'followup_date', 'created_by', 'created_at'
    ]
    list_filter = ['activity_type', 'requires_followup', 'activity_date', 'created_at']
    search_fields = ['title', 'description', 'contact__first_name', 'contact__last_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('contact', 'activity_type', 'title', 'description')
        }),
        ('Details', {
            'fields': ('activity_date', 'duration_minutes', 'direction')
        }),
        ('Related Items', {
            'fields': ('related_deal', 'related_task')
        }),
        ('Follow-up', {
            'fields': ('requires_followup', 'followup_date', 'followup_notes')
        }),
        ('Metadata', {
            'fields': ('created_by', 'created_at', 'updated_at')
        }),
    )
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('contact', 'created_by', 'related_deal', 'related_task')