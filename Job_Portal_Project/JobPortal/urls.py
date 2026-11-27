from django.urls import path
from JobPortal.views import *

urlpatterns = [
    path('', login_view, name='login_view'),
    path('register/', register_view, name='register_view'),
    path('logout/', logout_view, name='logout_view'),
    path('dashboard/', dashboard_view, name='dashboard_view'),
    path('profile/', profile_update_view, name='profile_update_view'),

    # Recruiter
    path('job-list/', job_list, name='job_list'),
    path('add-job/', add_job, name='add_job'),
    path('update-job/<str:id>/', update_job, name='update_job'),
    path('delete-job/<str:id>/', delete_job, name='delete_job'),
    path('applicants/<str:id>/', applicant_list, name='applicant_list'),

    # Jobseeker
    path('search-job/', search_job, name='search_job'),
    path('apply-job/<str:id>/', apply_job, name='apply_job'),
    path('my-applications/', my_application, name='my_application'),

    # Skill matching (Recruiter and Jobseeker)
    path('skill-match/', skill_match_view, name='skill_match_view'),
]
