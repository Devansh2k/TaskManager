from django.contrib import admin
from .models import Task

class TaskAdmin(admin.ModelAdmin):
    # Columns displayed in the admin list view
    list_display = ('id', 'title', 'assigned_to', 'status', 'due_date',  'created_at')
    
    # Filters in the right sidebar
    list_filter = ('status', )
    
    # Editable fields directly in the list view
    list_editable = ('status', 'due_date')
    
    # Optional: search by title or assigned user
    search_fields = ('title', 'assigned_to__username')

# Register the model
admin.site.register(Task, TaskAdmin)