from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
from django.utils import timezone
from .models import Task, SubTask, TaskEvent, TimeEntry
from .forms import TaskForm, SubTaskForm
from django.contrib.auth.views import LoginView


# Helper Functions
def is_admin(u):
    return u.is_staff

def is_employee(u):
    return not u.is_staff


# Dashboards
@login_required
def dashboard(request):
    """Admin dashboard shows all tasks"""
    if request.user.is_staff:
        tasks = Task.objects.all()
        return render(request, 'dashboard.html', {'tasks': tasks})
    else:
        return redirect('my_tasks')


@login_required
def my_tasks(request):
    """Employee dashboard shows only their tasks"""
    tasks = Task.objects.filter(assigned_to=request.user)
    return render(request, 'my_tasks.html', {'tasks': tasks})


# Task Creation (Admin only)
@user_passes_test(is_admin)
def task_create(request):
    form = TaskForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        task = form.save(commit=False)
        task.created_by = request.user
        task.save()
        TaskEvent.objects.create(task=task, actor=request.user, kind='create', note='Task created')
        return redirect('dashboard')
    return render(request, 'task_form.html', {'form': form})


# Task Details & Subtasks
@login_required
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not (request.user.is_staff or task.assigned_to == request.user):
        return HttpResponse(status=403)
    return render(request, 'task_detail.html', {'task': task, 'subform': SubTaskForm()})


@login_required
def subtask_add(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        form = SubTaskForm(request.POST)
        if form.is_valid():
            st = form.save(commit=False)
            st.task = task
            st.save()
            TaskEvent.objects.create(task=task, actor=request.user, kind='update', note=f"Added subtask: {st.title}")
    return redirect('task_detail', pk=pk)


@login_required
def subtask_toggle(request, sub_id):
    st = get_object_or_404(SubTask, id=sub_id)
    if not (request.user.is_staff or st.task.assigned_to == request.user):
        return HttpResponse(status=403)
    st.done = not st.done
    st.save()
    TaskEvent.objects.create(task=st.task, actor=request.user, kind='update', note=f"Marked '{st.title}' {'done' if st.done else 'not done'}")
    if request.headers.get('HX-Request'):
        return render(request, 'partials/task_progress.html', {'t': st.task})
    return redirect('task_detail', pk=st.task.id)


# Task Status
@login_required
def set_status(request, pk, status):
    task = get_object_or_404(Task, pk=pk)
    if not (request.user.is_staff or task.assigned_to == request.user):
        return HttpResponse(status=403)
    task.status = status
    task.save()
    TaskEvent.objects.create(task=task, actor=request.user, kind='status', note=f"Status → {status}")
    if request.headers.get('HX-Request'):
        return render(request, 'partials/task_progress.html', {'t': task})
    return redirect('task_detail', pk=pk)


# Timer (Employee only)
@login_required
@user_passes_test(is_employee)
def timer_start(request, pk):
    task = get_object_or_404(Task, pk=pk)
    open_entry = TimeEntry.objects.filter(task=task, user=request.user, clock_out__isnull=True).last()
    if not open_entry:
        TimeEntry.objects.create(task=task, user=request.user)
        TaskEvent.objects.create(task=task, actor=request.user, kind='time', note="Started timer")
    return redirect('task_detail', pk=pk)


@login_required
@user_passes_test(is_employee)
def timer_stop(request, pk):
    task = get_object_or_404(Task, pk=pk)
    open_entry = TimeEntry.objects.filter(task=task, user=request.user, clock_out__isnull=True).last()
    if open_entry:
        open_entry.clock_out = timezone.now()
        open_entry.save()
        TaskEvent.objects.create(task=task, actor=request.user, kind='time', note="Stopped timer")
    return redirect('task_detail', pk=pk)


# Task Progress Partial (HTMX)
@login_required
def task_progress_partial(request, pk):
    t = get_object_or_404(Task, pk=pk)
    return render(request, 'partials/task_progress.html', {'t': t})


# Login View
class RoleBasedLoginView(LoginView):
    template_name = 'Index.html'

    def get_success_url(self):
        user = self.request.user
        if user.is_superuser:
            return '/admin/'
        elif user.is_staff:
            return '/app/'
        else:
            return '/app/'


# Task Pool (Employee only)
@login_required
@user_passes_test(is_employee)
def task_pool(request):
    tasks = Task.objects.filter(status="pending")
    return render(request, "tasks/task_pool.html", {"tasks": tasks})


@login_required
@user_passes_test(is_employee)
def take_task(request, task_id):
    task = get_object_or_404(Task, id=task_id, assigned_to__isnull=True)
    if task.assigned_to is not None:
        return redirect('task_pool')
    task.assigned_to = request.user
    task.save()
    return redirect('my_tasks')
