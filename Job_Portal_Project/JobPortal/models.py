from django.db import models
from django.contrib.auth.models import User


class UserProfile(models.Model):
    USER_TYPE_CHOICES = [
        ('Recruiter', 'Recruiter'),
        ('Jobseeker', 'Jobseeker'),
    ]

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='user_profile',
        null=True,
    )
    display_name = models.CharField(max_length=100, null=True)
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, null=True)

    def __str__(self):
        return f'{self.display_name}-{self.user_type}'


class RecruiterProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='recruiter_profile',
        null=True,
    )
    company_name = models.CharField(max_length=200, null=True)
    company_description = models.TextField(null=True)
    website = models.URLField(null=True)
    location = models.CharField(max_length=200, null=True)

    def __str__(self):
        return f'{self.company_name}'


class JobseekerProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='jobseeker_profile',
        null=True,
    )
    skills = models.CharField(max_length=300, null=True)
    resume = models.FileField(upload_to='resume', null=True, blank=True)

    def __str__(self):
        return f'{self.user}'


class Job(models.Model):
    recruiter = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_job',
        null=True,
    )
    title = models.CharField(max_length=200, null=True)
    openings = models.PositiveIntegerField(null=True)
    category = models.CharField(max_length=100, null=True)
    description = models.TextField(null=True)
    skills = models.CharField(max_length=300, null=True)

    def __str__(self):
        return f'{self.title}'


class Application(models.Model):
    job = models.ForeignKey(
        Job,
        on_delete=models.CASCADE,
        related_name='job_application',
        null=True,
    )
    jobseeker = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_application',
        null=True,
    )
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.jobseeker}-{self.job}'
