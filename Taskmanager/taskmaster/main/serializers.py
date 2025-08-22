from rest_framework import serializers
from .models import Task, SubTask, TaskEvent, TimeEntry

class SubTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubTask
        fields = ['id','title','done']

class TaskSerializer(serializers.ModelSerializer):
    subtasks = SubTaskSerializer(many=True, read_only=True)
    percent_complete = serializers.IntegerField(read_only=True)
    class Meta:
        model = Task
        fields = ['id','project','title','description','assigned_to','start_date','due_date','priority','status','percent_complete','subtasks']

class TaskEventSerializer(serializers.ModelSerializer):
    actor_name = serializers.CharField(source='actor.username', read_only=True)
    class Meta:
        model = TaskEvent
        fields = ['id','kind','note','actor_name','at']

class TimeEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = TimeEntry
        fields = ['id','task','user','clock_in','clock_out','seconds']
