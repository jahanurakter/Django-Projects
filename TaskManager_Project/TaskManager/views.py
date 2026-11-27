from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from datetime import date
from TaskManager.models import *
from TaskManager.forms import *


def login_view(request):
    form_data = AuthenticationForm()
    if request.method == 'POST':
        form_data = AuthenticationForm(request, data = request.POST)
        if form_data.is_valid():
            user = form_data.get_user()
            if user:
                login(request, user)
                return redirect('dashboard_view')

    context = {
        'form_title': 'User Login Page',
        'form_btn': 'Login',
        'title': 'Login',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

def register_view(request):
    form_data = RegistrationForm()
    if request.method == 'POST':
        form_data = RegistrationForm(request.POST)
        if form_data.is_valid():
            form_data.save()
            return redirect('login_view')

    context = {
        'form_title': 'User Registration Page',
        'form_btn': 'Register',
        'title': 'Register',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def logout_view(request):
    logout(request)
    return redirect('login_view')

@login_required
def dashboard_view(request):
    tasks = Task.objects.filter(user = request.user)

    total_task = tasks.count()
    pending_task = tasks.filter(status = 'Pending').count()
    completed_task = tasks.filter(status = 'Completed').count()
    overdue_task = tasks.filter(status = 'Pending', due_date__lt = date.today()).count()

    context = {
        'total_task': total_task,
        'pending_task': pending_task,
        'completed_task': completed_task,
        'overdue_task': overdue_task,
    }

    return render(request, 'dashboard.html',context)

@login_required
def task_list(request):
    tasks = Task.objects.filter(user = request.user)

    context = {
        'tasks': tasks
    }

    return render(request, 'task-list.html',context)

@login_required
def add_task(request):
    form_data = TaskForm()
    if request.method == 'POST':
        form_data = TaskForm(request.POST)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.user = request.user
            form_data.save()
            return redirect('task_list')

    context = {
        'form_title': 'Add Task',
        'form_btn': 'Add Task',
        'title': 'Add Task',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def update_task(request, id):
    data = get_object_or_404(Task, id=id, user=request.user)

    form_data = TaskForm(instance=data)
    if request.method == 'POST':
        form_data = TaskForm(request.POST, instance=data)
        if form_data.is_valid():
            form_data.save()
            return redirect('task_list')

    context = {
        'form_title': 'Update Task',
        'form_btn': 'Update Task',
        'title': 'Update Task',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def delete_task(request, id):
    get_object_or_404(Task, id=id, user=request.user).delete()
    return redirect('task_list')

@login_required
def complete_task(request, id):
    data = get_object_or_404(Task, id=id, user=request.user)
    data.status = 'Completed'
    data.save()
    return redirect('task_list')
