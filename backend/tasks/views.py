from rest_framework import viewsets, status
from rest_framework.decorators import api_view, action, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
from .models import Company, Contact, Deal, Task,Activity
from .serializers import (
    CompanySerializer, ContactSerializer, DealSerializer,
    TaskSerializer, UserSerializer, ActivitySerializer,
    ActivityStatsSerializer, ContactActivitySerializer
)


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    print("=== LOGIN ATTEMPT ===")
    print(f"Request data: {request.data}")
    
    username = request.data.get('username')
    password = request.data.get('password')
    
    user = authenticate(username=username, password=password)
    
    if user:
        print(f"✅ User authenticated: {user.username}")
        
        # Get or create token
        token, created = Token.objects.get_or_create(user=user)
        print(f"Token: {token.key}")
        
        # Return user data without serializer
        response_data = {
            'token': token.key,
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'is_staff': user.is_staff,
                'is_superuser': user.is_superuser,
            }
        }
        print(f"Response data: {response_data}")
        print("=== LOGIN SUCCESS ===")
        
        return Response(response_data)
    else:
        print("❌ Authentication failed")
        return Response({'error': 'Invalid credentials'}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(['POST'])
def logout_view(request):
    if request.user.is_authenticated:
        request.user.auth_token.delete()
    return Response({'message': 'Logged out successfully'})


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats(request):
    user = request.user
    
    # Calculate overdue tasks
    overdue_tasks = Task.objects.filter(
        Q(created_by=user) | Q(assigned_to=user),
        due_date__lt=timezone.now(),
        status__in=['pending', 'in_progress']
    ).count()

    # Filter all stats by the authenticated user
    stats = {
        'total_contacts': Contact.objects.filter(created_by=user).count(),
        'total_companies': Company.objects.filter(created_by=user).count(),
        'total_deals': Deal.objects.filter(created_by=user).count(),
        'total_tasks': Task.objects.filter(
            Q(created_by=user) | Q(assigned_to=user)
        ).count(),
        'deals_by_stage': list(
            Deal.objects.filter(created_by=user)
            .values('stage')
            .annotate(count=Count('id'))
            .order_by('stage')
        ),
        'total_deal_value': Deal.objects.filter(created_by=user)
            .aggregate(total=Sum('amount'))['total'] or 0,
        'won_deals_value': Deal.objects.filter(
            created_by=user,
            stage='won'
        ).aggregate(total=Sum('amount'))['total'] or 0,
        'pending_tasks': Task.objects.filter(
            Q(created_by=user) | Q(assigned_to=user),
            status='pending'
        ).count(),
        'overdue_tasks': overdue_tasks,
        'recent_activities': Activity.objects.filter(
            created_by=user,
            activity_date__gte=timezone.now() - timedelta(days=7)
        ).count(),
        'pending_followups': Activity.objects.filter(
            created_by=user,
            requires_followup=True,
            followup_date__gte=timezone.now().date()
        ).count(),
    }
    return Response(stats)


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Filter by user's created companies
        queryset = Company.objects.filter(created_by=self.request.user)
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) |
                Q(industry__icontains=search) |
                Q(email__icontains=search)
            )
        
        return queryset.order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class ContactViewSet(viewsets.ModelViewSet):
    queryset = Contact.objects.all()
    serializer_class = ContactSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Filter by user's created contacts
        queryset = Contact.objects.filter(created_by=self.request.user)
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                Q(first_name__icontains=search) |
                Q(last_name__icontains=search) |
                Q(email__icontains=search) |
                Q(company__name__icontains=search)
            )
        
        # Filter by company
        company_id = self.request.query_params.get('company_id')
        if company_id:
            queryset = queryset.filter(company_id=company_id)
        
        return queryset.order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class DealViewSet(viewsets.ModelViewSet):
    queryset = Deal.objects.all()
    serializer_class = DealSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Filter by user's created deals
        queryset = Deal.objects.filter(created_by=self.request.user)
        
        # Filter by stage
        stage = self.request.query_params.get('stage')
        if stage:
            queryset = queryset.filter(stage=stage)
        
        # Filter by company
        company_id = self.request.query_params.get('company_id')
        if company_id:
            queryset = queryset.filter(company_id=company_id)
        
        # Filter by contact
        contact_id = self.request.query_params.get('contact_id')
        if contact_id:
            queryset = queryset.filter(contact_id=contact_id)
        
        return queryset.order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Filter by user's created tasks or assigned tasks
        queryset = Task.objects.filter(
            Q(created_by=self.request.user) | Q(assigned_to=self.request.user)
        )
        
        # Filter by status
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Filter by priority
        priority = self.request.query_params.get('priority')
        if priority:
            queryset = queryset.filter(priority=priority)
        
        # Filter by contact
        contact_id = self.request.query_params.get('contact_id')
        if contact_id:
            queryset = queryset.filter(contact_id=contact_id)
        
        # Filter by overdue tasks
        overdue = self.request.query_params.get('overdue')
        if overdue and overdue.lower() == 'true':
            queryset = queryset.filter(
                due_date__lt=timezone.now(),
                status__in=['pending', 'in_progress']
            )
        
        return queryset.order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

class ActivityViewSet(viewsets.ModelViewSet):
    """
    Activity ViewSet - REST API for managing contact activities.
    
    Provides full CRUD operations for the Activity model with:
    - User-based filtering (users only see their own activities)
    - Advanced filtering capabilities (by contact, type, date, etc.)
    - Custom endpoints for statistics and reporting
    - Follow-up management functionality
    
    API Endpoints:
    GET    /api/activities/              - List all activities with filters
    POST   /api/activities/              - Create new activity
    GET    /api/activities/{id}/         - Retrieve specific activity
    PUT    /api/activities/{id}/         - Update activity
    DELETE /api/activities/{id}/         - Delete activity
    GET    /api/activities/stats/        - Activity statistics
    GET    /api/activities/recent/       - Recent activities (last 7 days)
    GET    /api/activities/followups/    - Activities requiring follow-up
    POST   /api/activities/{id}/mark_followup_completed/ - Complete follow-up
    
    Authentication: Token-based authentication required for all endpoints.
    API endpoint for contact activities
    """
    queryset = Activity.objects.all()  # This line is CRITICAL
    serializer_class = ActivitySerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Activity.objects.select_related(
            'contact', 'created_by', 'related_deal', 'related_task', 'contact__company'
        ).filter(
            Q(created_by=self.request.user) | 
            Q(contact__created_by=self.request.user)
        )
        
        # Apply filters
        contact_id = self.request.query_params.get('contact_id')
        if contact_id:
            queryset = queryset.filter(contact_id=contact_id)
        
        company_id = self.request.query_params.get('company_id')
        if company_id:
            queryset = queryset.filter(contact__company_id=company_id)
        
        activity_type = self.request.query_params.get('activity_type')
        if activity_type:
            queryset = queryset.filter(activity_type=activity_type)
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        if start_date:
            queryset = queryset.filter(activity_date__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(activity_date__date__lte=end_date)
        
        # Filter by follow-up status
        followup_status = self.request.query_params.get('followup_status')
        if followup_status == 'required':
            queryset = queryset.filter(requires_followup=True)
        elif followup_status == 'overdue':
            queryset = queryset.filter(
                requires_followup=True,
                followup_date__lt=timezone.now().date()
            )
        elif followup_status == 'upcoming':
            queryset = queryset.filter(
                requires_followup=True,
                followup_date__gte=timezone.now().date()
            )
        
        # Filter by direction
        direction = self.request.query_params.get('direction')
        if direction:
            queryset = queryset.filter(direction=direction)
        
        # Filter by related deal
        deal_id = self.request.query_params.get('deal_id')
        if deal_id:
            queryset = queryset.filter(related_deal_id=deal_id)
        
        # Filter by created_by
        created_by = self.request.query_params.get('created_by')
        if created_by:
            queryset = queryset.filter(created_by_id=created_by)
        
        return queryset.order_by('-activity_date')
    
    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get activity statistics"""
        user = request.user
        thirty_days_ago = timezone.now() - timedelta(days=30)
        
        # Get total activities count
        total_activities = self.get_queryset().count()
        
        # Get activities by type
        activities_by_type = dict(
            self.get_queryset()
            .values('activity_type')
            .annotate(count=Count('id'))
            .values_list('activity_type', 'count')
        )
        
        # Get activities by day for last 7 days
        seven_days_ago = timezone.now() - timedelta(days=7)
        activities_by_day = {}
        for i in range(7):
            day = (timezone.now() - timedelta(days=i)).date()
            count = self.get_queryset().filter(
                activity_date__date=day
            ).count()
            activities_by_day[str(day)] = count
        
        # Get follow-up stats
        overdue_followups = self.get_queryset().filter(
            requires_followup=True,
            followup_date__lt=timezone.now().date()
        ).count()
        
        upcoming_followups = self.get_queryset().filter(
            requires_followup=True,
            followup_date__gte=timezone.now().date()
        ).count()
        
        stats = {
            'total_activities': total_activities,
            'activities_by_type': activities_by_type,
            'activities_by_day': activities_by_day,
            'overdue_followups': overdue_followups,
            'upcoming_followups': upcoming_followups,
        }
        
        serializer = ActivityStatsSerializer(stats)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def recent(self, request):
        """Get recent activities (last 7 days)"""
        seven_days_ago = timezone.now() - timedelta(days=7)
        recent_activities = self.get_queryset().filter(
            activity_date__gte=seven_days_ago
        )[:50]  # Limit to 50 most recent
        serializer = self.get_serializer(recent_activities, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def followups(self, request):
        """Get all activities requiring follow-up"""
        followup_activities = self.get_queryset().filter(
            requires_followup=True
        ).order_by('followup_date')
        serializer = self.get_serializer(followup_activities, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def timeline(self, request):
        """Get activities for timeline view with pagination"""
        page = self.paginate_queryset(self.get_queryset())
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(self.get_queryset(), many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def mark_followup_completed(self, request, pk=None):
        """Mark follow-up as completed"""
        activity = self.get_object()
        if not activity.requires_followup:
            return Response(
                {'error': 'This activity does not require follow-up'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        activity.requires_followup = False
        activity.followup_notes = request.data.get('notes', '')
        activity.save()
        
        serializer = self.get_serializer(activity)
        return Response(serializer.data)


@api_view(['GET'])
def contact_activity_summary(request, contact_id):
    """Get contact with their recent activities"""
    try:
        contact = Contact.objects.get(id=contact_id, created_by=request.user)
    except Contact.DoesNotExist:
        return Response(
            {'error': 'Contact not found'},
            status=status.HTTP_404_NOT_FOUND
        )
    
    # Get recent activities (last 30 days)
    thirty_days_ago = timezone.now() - timedelta(days=30)
    recent_activities = contact.activities.filter(
        activity_date__gte=thirty_days_ago
    ).order_by('-activity_date')[:10]
    
    # Get activity statistics
    activity_stats = {
        'total': contact.activities.count(),
        'recent': recent_activities.count(),
        'by_type': dict(
            contact.activities
            .values('activity_type')
            .annotate(count=Count('id'))
            .values_list('activity_type', 'count')
        ),
        'pending_followups': contact.activities.filter(
            requires_followup=True,
            followup_date__gte=timezone.now().date()
        ).count(),
    }
    
    data = {
        'contact': ContactSerializer(contact).data,
        'recent_activities': ActivitySerializer(recent_activities, many=True).data,
        'stats': activity_stats
    }
    
    return Response(data)

