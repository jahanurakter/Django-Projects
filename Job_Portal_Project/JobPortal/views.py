from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.db.models import Q
from django.shortcuts import render, redirect, get_object_or_404
from JobPortal.models import *
from JobPortal.forms import *


def get_user_type(user):
    try:
        return user.user_profile.user_type
    except:
        return None


def skill_set(text):
    # "Python, Django" -> {'python', 'django'}
    if not text:
        return set()
    return set(s.strip().lower() for s in text.split(',') if s.strip())


def skill_match(job_skills, seeker_skills):
    job_set = skill_set(job_skills)
    seeker_set = skill_set(seeker_skills)
    common = job_set & seeker_set
    if not job_set:
        return 0, []
    percent = round(len(common) * 100 / len(job_set))
    return percent, sorted(common)


def login_view(request):
    form_data = AuthenticationForm()
    if request.method == 'POST':
        form_data = AuthenticationForm(request, data=request.POST)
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

    return render(request, 'master/base-form.html', context)


def register_view(request):
    form_data = RegistrationForm()
    if request.method == 'POST':
        form_data = RegistrationForm(request.POST)
        if form_data.is_valid():
            user = form_data.save()
            UserProfile.objects.create(
                user=user,
                display_name=form_data.cleaned_data['display_name'],
                user_type=form_data.cleaned_data['user_type'],
            )
            return redirect('login_view')

    context = {
        'form_title': 'User Registration Page',
        'form_btn': 'Register',
        'title': 'Register',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html', context)


@login_required
def logout_view(request):
    logout(request)
    return redirect('login_view')


@login_required
def profile_update_view(request):
    user_type = get_user_type(request.user)
    if user_type == 'Recruiter':
        FormClass = RecruiterProfileForm
        profile_data = RecruiterProfile.objects.filter(user=request.user).first()
        form_title = 'Company Information'
    elif user_type == 'Jobseeker':
        FormClass = JobseekerProfileForm
        profile_data = JobseekerProfile.objects.filter(user=request.user).first()
        form_title = 'Jobseeker Profile (Skills & Resume)'
    else:
        messages.warning(request, 'User type not found')
        return redirect('login_view')

    form_data = FormClass(instance=profile_data)
    if request.method == 'POST':
        form_data = FormClass(request.POST, request.FILES, instance=profile_data)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.user = request.user
            form_data.save()
            messages.success(request, 'Profile saved successfully')
            return redirect('dashboard_view')

    context = {
        'form_title': form_title,
        'form_btn': 'Save Profile',
        'title': 'Profile',
        'form_data': form_data
    }
    return render(request, 'master/base-form.html', context)


@login_required
def dashboard_view(request):
    user_type = get_user_type(request.user)
    if user_type == 'Recruiter':
        if not RecruiterProfile.objects.filter(user=request.user).exists():
            messages.warning(request, 'Please create your company profile first')
            return redirect('profile_update_view')
        jobs = Job.objects.filter(recruiter=request.user)
        context = {
            'title': 'Dashboard',
            'user_type': user_type,
            'total_job': jobs.count(),
            'total_opening': sum(j.openings or 0 for j in jobs),
            'total_application': Application.objects.filter(job__recruiter=request.user).count(),
        }
    elif user_type == 'Jobseeker':
        if not JobseekerProfile.objects.filter(user=request.user).exists():
            messages.warning(request, 'Please create your profile first')
            return redirect('profile_update_view')
        seeker = request.user.jobseeker_profile
        matched = 0
        for job in Job.objects.all():
            percent, common = skill_match(job.skills, seeker.skills)
            if percent > 0:
                matched += 1
        context = {
            'title': 'Dashboard',
            'user_type': user_type,
            'total_available': Job.objects.count(),
            'total_matched': matched,
            'total_applied': Application.objects.filter(jobseeker=request.user).count(),
        }
    else:
        messages.warning(request, 'User type not found')
        return redirect('login_view')

    return render(request, 'dashboard.html', context)


# ------------------------------ Recruiter
@login_required
def job_list(request):
    if get_user_type(request.user) != 'Recruiter':
        return redirect('dashboard_view')

    context = {
        'title': 'My Jobs',
        'jobs': Job.objects.filter(recruiter=request.user)
    }
    return render(request, 'job-list.html', context)


@login_required
def add_job(request):
    if get_user_type(request.user) != 'Recruiter':
        return redirect('dashboard_view')

    form_data = JobForm()
    if request.method == 'POST':
        form_data = JobForm(request.POST)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.recruiter = request.user
            form_data.save()
            messages.success(request, 'Job posted successfully')
            return redirect('job_list')

    context = {
        'form_title': 'Post a Job',
        'form_btn': 'Post Job',
        'title': 'Post Job',
        'form_data': form_data
    }
    return render(request, 'master/base-form.html', context)


@login_required
def update_job(request, id):
    data = get_object_or_404(Job, id=id, recruiter=request.user)

    form_data = JobForm(instance=data)
    if request.method == 'POST':
        form_data = JobForm(request.POST, instance=data)
        if form_data.is_valid():
            form_data = form_data.save(commit=False)
            form_data.recruiter = request.user
            form_data.save()
            messages.success(request, 'Job updated successfully')
            return redirect('job_list')

    context = {
        'form_title': 'Update Job',
        'form_btn': 'Update Job',
        'title': 'Update Job',
        'form_data': form_data
    }
    return render(request, 'master/base-form.html', context)


@login_required
def delete_job(request, id):
    get_object_or_404(Job, id=id, recruiter=request.user).delete()
    messages.success(request, 'Job deleted successfully')
    return redirect('job_list')


@login_required
def applicant_list(request, id):
    job = get_object_or_404(Job, id=id, recruiter=request.user)
    applications = Application.objects.filter(job=job)

    data_list = []
    for app in applications:
        seeker = JobseekerProfile.objects.filter(user=app.jobseeker).first()
        percent, common = skill_match(job.skills, seeker.skills if seeker else '')
        data_list.append({'application': app, 'seeker': seeker, 'percent': percent})

    context = {
        'title': 'Applicants',
        'job': job,
        'data_list': data_list,
    }
    return render(request, 'applicants.html', context)


# ------------------------------ Jobseeker
@login_required
def search_job(request):
    if get_user_type(request.user) != 'Jobseeker':
        return redirect('dashboard_view')

    query = request.GET.get('q', '')
    jobs = Job.objects.all()
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) |
            Q(category__icontains=query) |
            Q(skills__icontains=query) |
            Q(description__icontains=query)
        )

    applied_ids = list(
        Application.objects.filter(jobseeker=request.user).values_list('job_id', flat=True)
    )

    context = {
        'title': 'Search Jobs',
        'jobs': jobs,
        'query': query,
        'applied_ids': applied_ids,
    }
    return render(request, 'search-job.html', context)


@login_required
def apply_job(request, id):
    if get_user_type(request.user) != 'Jobseeker':
        return redirect('dashboard_view')

    job = get_object_or_404(Job, id=id)
    obj, created = Application.objects.get_or_create(job=job, jobseeker=request.user)
    if created:
        messages.success(request, 'Applied successfully')
    else:
        messages.warning(request, 'You have already applied for this job')
    return redirect('search_job')


@login_required
def my_application(request):
    context = {
        'title': 'My Applications',
        'applications': Application.objects.filter(jobseeker=request.user)
    }
    return render(request, 'my-applications.html', context)


# ------------------------------ Skill matching
@login_required
def skill_match_view(request):
    user_type = get_user_type(request.user)
    match_list = []

    if user_type == 'Jobseeker':
        seeker = JobseekerProfile.objects.filter(user=request.user).first()
        if not seeker:
            messages.warning(request, 'Please create your profile first')
            return redirect('profile_update_view')
        applied_ids = list(
            Application.objects.filter(jobseeker=request.user).values_list('job_id', flat=True)
        )
        for job in Job.objects.all():
            percent, common = skill_match(job.skills, seeker.skills)
            if percent > 0:
                match_list.append({'job': job, 'percent': percent, 'common': common,
                                   'applied': job.id in applied_ids})

    elif user_type == 'Recruiter':
        for job in Job.objects.filter(recruiter=request.user):
            for seeker in JobseekerProfile.objects.all():
                percent, common = skill_match(job.skills, seeker.skills)
                if percent > 0:
                    match_list.append({'job': job, 'seeker': seeker, 'percent': percent, 'common': common})
    else:
        return redirect('login_view')

    match_list.sort(key=lambda x: x['percent'], reverse=True)

    context = {
        'title': 'Skill Matching',
        'user_type': user_type,
        'match_list': match_list,
    }
    return render(request, 'skill-match.html', context)
