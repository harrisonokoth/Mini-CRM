from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class Company(models.Model):
    name = models.CharField(max_length=200)
    industry = models.CharField(max_length=100, blank=True)
    website = models.URLField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    email = models.EmailField(blank=True)
    address = models.TextField(blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='companies')

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Companies'

    def __str__(self):
        return self.name


class Contact(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True)
    position = models.CharField(max_length=100, blank=True)
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='contacts')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='contacts')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Deal(models.Model):
    STAGE_CHOICES = [
        ('lead', 'Lead'),
        ('qualified', 'Qualified'),
        ('proposal', 'Proposal'),
        ('negotiation', 'Negotiation'),
        ('won', 'Won'),
        ('lost', 'Lost'),
    ]

    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='lead')
    probability = models.IntegerField(default=0, help_text='Win probability (0-100%)')
    expected_close_date = models.DateField(null=True, blank=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='deals')
    contact = models.ForeignKey(Contact, on_delete=models.SET_NULL, null=True, blank=True, related_name='deals')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='deals')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Task(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium')
    due_date = models.DateTimeField(null=True, blank=True)
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, null=True, blank=True, related_name='tasks')
    deal = models.ForeignKey(Deal, on_delete=models.CASCADE, null=True, blank=True, related_name='tasks')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_tasks')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_tasks')

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Activity(models.Model):
    """
    Activity Model - Tracks all customer interactions in the CRM.
    
    This model serves as the central hub for tracking all contact activities:
    - Phone calls, emails, meetings, notes
    - Task and deal lifecycle events
    - Follow-up reminders and tracking
    
    Key Features:
    1. Flexible activity types with extensible design
    2. Follow-up tracking with overdue detection
    3. Relationship linking to contacts, deals, and tasks
    4. Generic foreign key for future extensibility
    5. User-based permissions and ownership
    
    Tracks all activities/interactions with contacts
    """
    ACTIVITY_TYPES = [
        ('call', 'Phone Call'),
        ('email', 'Email'),
        ('meeting', 'Meeting'),
        ('note', 'Internal Note'),
        ('task_created', 'Task Created'),
        ('task_completed', 'Task Completed'),
        ('deal_created', 'Deal Created'),
        ('deal_updated', 'Deal Updated'),
        ('other', 'Other'),
    ]
    
    contact = models.ForeignKey(
        Contact, 
        on_delete=models.CASCADE, 
        related_name='activities'
    )
    activity_type = models.CharField(
        max_length=20, 
        choices=ACTIVITY_TYPES,
        default='other'
    )
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    
    # Optional foreign keys to related objects
    related_deal = models.ForeignKey(
        Deal, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='activities'
    )
    related_task = models.ForeignKey(
        Task, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='activities'
    )
    
    activity_date = models.DateTimeField(default=timezone.now)
    duration_minutes = models.IntegerField(null=True, blank=True)
    
    # For emails/calls
    direction = models.CharField(
        max_length=10, 
        choices=[('incoming', 'Incoming'), ('outgoing', 'Outgoing')],
        blank=True
    )
    
    # Follow-up tracking
    requires_followup = models.BooleanField(default=False)
    followup_date = models.DateField(null=True, blank=True)
    followup_notes = models.TextField(blank=True)
    
    # Generic foreign key for other related objects
    content_type = models.ForeignKey(
        ContentType, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    object_id = models.PositiveIntegerField(null=True, blank=True)
    content_object = GenericForeignKey('content_type', 'object_id')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='created_activities'
    )
    
    class Meta:
        ordering = ['-activity_date', '-created_at']
        verbose_name_plural = 'Activities'
        indexes = [
            models.Index(fields=['contact', 'activity_date']),
            models.Index(fields=['activity_type']),
            models.Index(fields=['requires_followup', 'followup_date']),
        ]
    
    def __str__(self):
        return f"{self.get_activity_type_display()}: {self.title} - {self.contact.full_name}"
    
    @property
    def is_overdue_followup(self):
        """Check if follow-up is overdue"""
        if self.requires_followup and self.followup_date:
            return self.followup_date < timezone.now().date()
        return False
    
    def save(self, *args, **kwargs):
        # Auto-set activity date to now if not specified
        if not self.activity_date:
            self.activity_date = timezone.now()
        super().save(*args, **kwargs)