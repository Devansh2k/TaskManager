from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Project(models.Model):
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='owned_projects')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

PRIORITY = (('low', 'Low'), ('med', 'Medium'), ('high', 'High'))
STATUS = (
    ('todo', 'To Do'),
    ('in_progress', 'In Progress'),
    ('blocked', 'Blocked'),
    ('done', 'Done'),
)

class Task(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks', null=True, blank=True)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_tasks")    
    start_date = models.DateField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=10, choices=PRIORITY, default='med')
    status = models.CharField(max_length=20, choices=STATUS, default='todo')
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_tasks')
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def percent_complete(self):
        subs = self.subtasks.all()
        if not subs.exists():
            return 100 if self.status == 'done' else (50 if self.status == 'in_progress' else 0)
        done = subs.filter(done=True).count()
        return int(100 * done / subs.count())

    def __str__(self):
        return self.title

class SubTask(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='subtasks')
    title = models.CharField(max_length=160)
    done = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.title} ({'✓' if self.done else '✗'})"

class TaskEvent(models.Model):
    """Timeline entries (status change, edits, comments)."""
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='events')
    actor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)
    kind = models.CharField(max_length=40, default='update')  # comment|status|assign|create|time

    class Meta:
        ordering = ['-at']

class TimeEntry(models.Model):
    """Per-task time tracking; open entry has clock_out=None."""
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='time_entries')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    clock_in = models.DateTimeField(default=timezone.now)
    clock_out = models.DateTimeField(null=True, blank=True)

    @property
    def seconds(self):
        end = self.clock_out or timezone.now()
        return int((end - self.clock_in).total_seconds())
    
    def stop(self):
     if not self.clock_out:
        self.clock_out = timezone.now()
        self.save()
        
