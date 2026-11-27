from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from Portfolio.models import *
from Portfolio.forms import *
from django.http import HttpResponse
from django.utils.text import slugify
from Portfolio.cv_pdf import make_cv_pdf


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
def home_view(request):
    try:
        profile = request.user.user_profile
    except:
        messages.warning(request, 'Please update your profile first')
        return redirect('update_profile')

    context = {
        'profile': profile
    }

    return render(request, 'home.html',context)

@login_required
def about_view(request):
    try:
        profile = request.user.user_profile
    except:
        messages.warning(request, 'Please update your profile first')
        return redirect('update_profile')

    context = {
        'profile': profile
    }

    return render(request, 'about.html',context)

@login_required
def skills_view(request):
    context = {
        'skills': Skill.objects.filter(user = request.user)
    }

    return render(request, 'skills.html',context)

@login_required
def projects_view(request):
    context = {
        'projects': Project.objects.filter(user = request.user)
    }

    return render(request, 'projects.html',context)

@login_required
def experience_view(request):
    context = {
        'experiences': Experience.objects.filter(user = request.user)
    }

    return render(request, 'experience.html',context)

@login_required
def education_view(request):
    context = {
        'educations': Education.objects.filter(user = request.user)
    }

    return render(request, 'education.html',context)

def get_cv_data(user, profile):
    # Skills are grouped by level, like "Category: item, item" in the CV
    skills = []
    for level in ['Expert', 'Intermediate', 'Beginner']:
        names = [data.skill_name for data in Skill.objects.filter(user = user, proficiency_level = level)]
        if names:
            skills.append({'level': level, 'names': ', '.join(names)})

    experiences = []
    for data in Experience.objects.filter(user = user).order_by('-start_date'):
        start = data.start_date.strftime('%B %Y')
        end = data.end_date.strftime('%B %Y') if data.end_date else 'Present'
        experiences.append({
            'position': data.position or '',
            'company': data.company_name or '',
            'duration': f'{start} - {end}',
            'points': [line.strip() for line in (data.description or '').splitlines() if line.strip()],
        })

    educations = []
    for data in Education.objects.filter(user = user).order_by('-passing_year'):
        educations.append({
            'degree': data.degree or '',
            'institute': data.institute_name or '',
            'year': str(data.passing_year or ''),
            'result': data.result or '',
        })

    projects = []
    for data in Project.objects.filter(user = user):
        projects.append({
            'title': data.title or '',
            'points': [line.strip() for line in (data.description or '').splitlines() if line.strip()],
            'technology': data.technology_used or '',
            'link': data.project_link or '',
        })

    return {
        'name': profile.name or '',
        'designation': profile.designation or '',
        'email': profile.email or '',
        'phone': profile.phone or '',
        'summary': [line.strip() for line in (profile.bio or '').splitlines() if line.strip()],
        'skills': skills,
        'experiences': experiences,
        'educations': educations,
        'projects': projects,
    }

@login_required
def cv_view(request):
    try:
        profile = request.user.user_profile
    except:
        messages.warning(request, 'Please update your profile first')
        return redirect('update_profile')

    context = {
        'cv': get_cv_data(request.user, profile)
    }

    return render(request, 'cv.html',context)

@login_required
def download_cv(request):
    try:
        profile = request.user.user_profile
    except:
        messages.warning(request, 'Please update your profile first')
        return redirect('update_profile')

    cv = get_cv_data(request.user, profile)
    pdf_file = make_cv_pdf(cv)

    file_name = slugify(cv['name']) or 'my'
    response = HttpResponse(pdf_file, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{file_name}-cv.pdf"'
    return response




@login_required
def dashboard_view(request):
    try:
        profile = request.user.user_profile
    except:
        profile = None

    context = {
        'profile': profile,
        'skills': Skill.objects.filter(user = request.user),
        'projects': Project.objects.filter(user = request.user),
        'experiences': Experience.objects.filter(user = request.user),
        'educations': Education.objects.filter(user = request.user),
    }

    return render(request, 'dashboard.html',context)

@login_required
def update_profile(request):
    try:
        profile_data = request.user.user_profile
    except:
        profile_data = None

    form_data = ProfileForm(instance=profile_data)
    if request.method == 'POST':
        form_data = ProfileForm(request.POST, request.FILES, instance=profile_data)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.user = request.user
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Update Profile',
        'form_btn': 'Update Profile',
        'title': 'Update Profile',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def add_skill(request):
    form_data = SkillForm()
    if request.method == 'POST':
        form_data = SkillForm(request.POST)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.user = request.user
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Add Skill',
        'form_btn': 'Add Skill',
        'title': 'Add Skill',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def update_skill(request, id):
    data = get_object_or_404(Skill, id=id, user=request.user)

    form_data = SkillForm(instance=data)
    if request.method == 'POST':
        form_data = SkillForm(request.POST, instance=data)
        if form_data.is_valid():
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Update Skill',
        'form_btn': 'Update Skill',
        'title': 'Update Skill',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

def delete_skill(request, id):
    get_object_or_404(Skill, id = id).delete()
    return redirect('dashboard_view')

@login_required
def add_project(request):
    form_data = ProjectForm()
    if request.method == 'POST':
        form_data = ProjectForm(request.POST, request.FILES)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.user = request.user
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Add Project',
        'form_btn': 'Add Project',
        'title': 'Add Project',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def update_project(request, id):
    data = get_object_or_404(Project, id=id, user=request.user)

    form_data = ProjectForm(instance=data)
    if request.method == 'POST':
        form_data = ProjectForm(request.POST, request.FILES, instance=data)
        if form_data.is_valid():
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Update Project',
        'form_btn': 'Update Project',
        'title': 'Update Project',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

def delete_project(request,id):
    get_object_or_404(Project, id = id).delete()
    return redirect('dashboard_view')

@login_required
def add_experience(request):
    form_data = ExperienceForm()
    if request.method == 'POST':
        form_data = ExperienceForm(request.POST)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.user = request.user
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Add Experience',
        'form_btn': 'Add Experience',
        'title': 'Add Experience',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def update_experience(request, id):
    data = get_object_or_404(Experience, id=id, user=request.user)

    form_data = ExperienceForm(instance=data)
    if request.method == 'POST':
        form_data = ExperienceForm(request.POST, instance=data)
        if form_data.is_valid():
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Update Experience',
        'form_btn': 'Update Experience',
        'title': 'Update Experience',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)
def delete_experience(request,id):
    get_object_or_404(Experience, id = id).delete()
    return redirect('dashboard_view')

@login_required
def add_education(request):
    form_data = EducationForm()
    if request.method == 'POST':
        form_data = EducationForm(request.POST)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.user = request.user
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Add Education',
        'form_btn': 'Add Education',
        'title': 'Add Education',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def update_education(request, id):
    data = get_object_or_404(Education, id=id, user=request.user)

    form_data = EducationForm(instance=data)
    if request.method == 'POST':
        form_data = EducationForm(request.POST, instance=data)
        if form_data.is_valid():
            form_data.save()
            return redirect('dashboard_view')

    context = {
        'form_title': 'Update Education',
        'form_btn': 'Update Education',
        'title': 'Update Education',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

def delete_education(request,id):
    get_object_or_404(Education, id = id).delete()
    return redirect('dashboard_view')
