from django.urls import path
from Portfolio.views import *

urlpatterns = [
    path('', login_view, name='login_view'),
    path('register/',register_view, name='register_view'),
    path('logout/',logout_view, name='logout_view'),

    path('home/', home_view, name='home_view'),
    path('about/', about_view, name='about_view'),
    path('skills/', skills_view, name='skills_view'),
    path('projects/', projects_view, name='projects_view'),
    path('experience/', experience_view, name='experience_view'),
    path('education/', education_view, name='education_view'),
    path('cv/', cv_view, name='cv_view'),
    path('download-cv/', download_cv, name='download_cv'),

    path('dashboard/', dashboard_view, name='dashboard_view'),
    path('update-profile/',update_profile, name='update_profile'),
    path('add-skill/',add_skill, name='add_skill'),
    path('update-skill/<str:id>/',update_skill, name='update_skill'),
    path('delete-skill/<str:id>/',delete_skill, name='delete_skill'),
    path('add-project/',add_project, name='add_project'),
    path('update-project/<str:id>/',update_project, name='update_project'),
    path('delete-project/<str:id>/',delete_project, name='delete_project'),
    path('add-experience/',add_experience, name='add_experience'),
    path('update-experience/<str:id>/',update_experience, name='update_experience'),
    path('delete-experience/<str:id>/',delete_experience, name='delete_experience'),
    path('add-education/',add_education, name='add_education'),
    path('update-education/<str:id>/',update_education, name='update_education'),
    path('delete-education/<str:id>/',delete_education, name='delete_education'),
]