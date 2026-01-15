from rest_framework import serializers
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.contenttypes.models import ContentType
from .models import Company, Contact, Deal, Task, Activity


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class CompanySerializer(serializers.ModelSerializer):
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    contacts_count = serializers.SerializerMethodField()
    deals_count = serializers.SerializerMethodField()

    class Meta:
        model = Company
        fields = ['id', 'name', 'industry', 'website', 'phone', 'email', 'address',
                  'notes', 'created_at', 'updated_at', 'created_by', 'created_by_name',
                  'contacts_count', 'deals_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']

    def get_contacts_count(self, obj):
        return obj.contacts.count()

    def get_deals_count(self, obj):
        return obj.deals.count()


class ContactSerializer(serializers.ModelSerializer):
    full_name = serializers.ReadOnlyField()
    company_name = serializers.CharField(source='company.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    activities_count = serializers.SerializerMethodField()
    tasks_count = serializers.SerializerMethodField()
    deals_count = serializers.SerializerMethodField()

    class Meta:
        model = Contact
        fields = ['id', 'first_name', 'last_name', 'full_name', 'email', 'phone',
                  'position', 'company', 'company_name', 'notes', 'created_at',
                  'updated_at', 'created_by', 'created_by_name',
                  'activities_count', 'tasks_count', 'deals_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by', 'full_name']

    def get_activities_count(self, obj):
        return obj.activities.count()

    def get_tasks_count(self, obj):
        return obj.tasks.count()

    def get_deals_count(self, obj):
        return obj.deals.count()


class DealSerializer(serializers.ModelSerializer):
    company_name = serializers.CharField(source='company.name', read_only=True)
    contact_name = serializers.CharField(source='contact.full_name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    activities_count = serializers.SerializerMethodField()

    class Meta:
        model = Deal
        fields = ['id', 'title', 'amount', 'stage', 'probability', 'expected_close_date',
                  'company', 'company_name', 'contact', 'contact_name', 'notes',
                  'created_at', 'updated_at', 'created_by', 'created_by_name']
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']

    def get_activities_count(self, obj):
        return obj.activities.count()


class TaskSerializer(serializers.ModelSerializer):
    contact_name = serializers.CharField(source='contact.full_name', read_only=True)
    deal_title = serializers.CharField(source='deal.title', read_only=True)
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    activities_count = serializers.SerializerMethodField()

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'priority', 'due_date',
                  'contact', 'contact_name', 'deal', 'deal_title', 'assigned_to',
                  'assigned_to_name', 'created_at', 'updated_at', 'created_by',
                  'created_by_name','activities_count']
        read_only_fields = ['id', 'created_at', 'updated_at', 'created_by']

    def get_activities_count(self, obj):
        return obj.activities.count()


class ActivitySerializer(serializers.ModelSerializer):
    contact_name = serializers.CharField(source='contact.full_name', read_only=True)
    activity_type_display = serializers.CharField(
        source='get_activity_type_display', 
        read_only=True
    )
    created_by_name = serializers.CharField(source='created_by.username', read_only=True)
    related_deal_title = serializers.CharField(source='related_deal.title', read_only=True, allow_null=True)
    related_task_title = serializers.CharField(source='related_task.title', read_only=True, allow_null=True)
    is_overdue_followup = serializers.BooleanField(read_only=True)
    company_name = serializers.CharField(source='contact.company.name', read_only=True, allow_null=True)
    
    # For creating activities
    company_id = serializers.IntegerField(write_only=True, required=False)
    
    class Meta:
        model = Activity
        fields = [
            'id', 'contact', 'contact_name', 'company_name', 'activity_type', 'activity_type_display',
            'title', 'description', 'related_deal', 'related_deal_title',
            'related_task', 'related_task_title', 'activity_date', 
            'duration_minutes', 'direction', 'requires_followup',
            'followup_date', 'followup_notes', 'is_overdue_followup',
            'content_type', 'object_id', 'company_id',
            'created_by', 'created_by_name', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_by', 'created_at', 'updated_at']
    
    def validate(self, data):
        """Custom validation"""
        # Validate followup date if required
        if data.get('requires_followup') and not data.get('followup_date'):
            raise serializers.ValidationError({
                'followup_date': 'Follow-up date is required when follow-up is needed.'
            })
        
        # Validate followup date is not in the past when creating
        if data.get('followup_date') and data['followup_date'] < timezone.now().date():
            # Allow past dates only for existing activities being updated
            if not self.instance:
                raise serializers.ValidationError({
                    'followup_date': 'Follow-up date cannot be in the past.'
                })
        
        return data
    
    def create(self, validated_data):
        # Remove company_id from validated_data (it's for frontend use)
        validated_data.pop('company_id', None)
        
        # Set created_by from request user
        validated_data['created_by'] = self.context['request'].user
        return super().create(validated_data)


class ActivityStatsSerializer(serializers.Serializer):
    """Serializer for activity statistics"""
    total_activities = serializers.IntegerField()
    activities_by_type = serializers.DictField(child=serializers.IntegerField())
    activities_by_day = serializers.DictField(child=serializers.IntegerField())
    overdue_followups = serializers.IntegerField()
    upcoming_followups = serializers.IntegerField()


class ContactActivitySerializer(serializers.ModelSerializer):
    """Serializer for contact with recent activities"""
    activities = ActivitySerializer(many=True, read_only=True)
    recent_activities_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Contact
        fields = [
            'id', 'first_name', 'last_name', 'full_name', 'email', 'phone',
            'company', 'activities', 'recent_activities_count'
        ]
    
    def get_recent_activities_count(self, obj):
        # Count activities from last 30 days
        thirty_days_ago = timezone.now() - timezone.timedelta(days=30)
        return obj.activities.filter(activity_date__gte=thirty_days_ago).count()