from django import forms
from .models import Task, SubTask

class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['project','title','description','assigned_to','start_date','due_date','priority','status']

class SubTaskForm(forms.ModelForm):
    class Meta:
        model = SubTask
        fields = ['title','done']