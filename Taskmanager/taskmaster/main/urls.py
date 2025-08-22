from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('tasks/new/', views.task_create, name='task_create'),
    path('tasks/<int:pk>/', views.task_detail, name='task_detail'),
    path('tasks/<int:pk>/status/<str:status>/', views.set_status, name='set_status'),
    path('tasks/<int:pk>/timer/start/', views.timer_start, name='timer_start'),
    path('tasks/<int:pk>/timer/stop/', views.timer_stop, name='timer_stop'),
    path('tasks/<int:pk>/progress/', views.task_progress_partial, name='task_progress_partial'),
    path('subtasks/<int:sub_id>/toggle/', views.subtask_toggle, name='subtask_toggle'),
    path('tasks/<int:pk>/subtasks/add/', views.subtask_add, name='subtask_add'),
    path('tasks/', views.task_pool, name='task_pool'),        # pool of unassigned tasks
    path('tasks/my/', views.my_tasks, name='my_tasks'),     # employee’s tasks
    path('tasks/take/<int:task_id>/', views.take_task, name='take_task'),
]
