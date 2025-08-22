from rest_framework import viewsets, routers, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Task, SubTask, TaskEvent, TimeEntry
from .serializers import TaskSerializer, SubTaskSerializer, TaskEventSerializer, TimeEntrySerializer

class IsAdminOrAssignee(permissions.BasePermission):
    def has_object_permission(self, request, view, obj):
        return request.user.is_staff or getattr(obj, 'assigned_to', None) == request.user

class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all().select_related('assigned_to','project')
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated, IsAdminOrAssignee]

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.is_staff:
            return qs
        return qs.filter(assigned_to=self.request.user)

    @action(detail=True, methods=['post'])
    def start_timer(self, request, pk=None):
        task = self.get_object()
        if not (request.user.is_staff or task.assigned_to == request.user):
            return Response(status=403)
        if not TimeEntry.objects.filter(task=task, user=request.user, clock_out__isnull=True).exists():
            TimeEntry.objects.create(task=task, user=request.user)
            TaskEvent.objects.create(task=task, actor=request.user, kind='time', note='Started timer (API)')
        return Response({'status':'started'})

    @action(detail=True, methods=['post'])
    def stop_timer(self, request, pk=None):
        task = self.get_object()
        open_entry = TimeEntry.objects.filter(task=task, user=request.user, clock_out__isnull=True).last()
        if open_entry:
            open_entry.clock_out = timezone.now(); open_entry.save()
            TaskEvent.objects.create(task=task, actor=request.user, kind='time', note='Stopped timer (API)')
        return Response({'status':'stopped'})

class SubTaskViewSet(viewsets.ModelViewSet):
    queryset = SubTask.objects.all()
    serializer_class = SubTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

class TaskEventViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TaskEvent.objects.all()
    serializer_class = TaskEventSerializer
    permission_classes = [permissions.IsAuthenticated]

class TimeEntryViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TimeEntry.objects.all()
    serializer_class = TimeEntrySerializer
    permission_classes = [permissions.IsAuthenticated]

router = routers.DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')
router.register(r'subtasks', SubTaskViewSet, basename='subtask')
router.register(r'events', TaskEventViewSet, basename='event')
router.register(r'time', TimeEntryViewSet, basename='time')
