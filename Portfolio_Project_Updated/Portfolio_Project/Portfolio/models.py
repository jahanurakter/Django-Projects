from django.db import models
from django.contrib.auth.models import User


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='user_profile',
        null=True,
    )
    name = models.CharField(max_length=200, null=True)
    designation = models.CharField(max_length=200, null=True)
    bio = models.TextField(null=True)
    email = models.EmailField(null=True)
    phone = models.CharField(max_length=20, null=True)
    photo = models.ImageField(upload_to='media/photo',null=True)

    def __str__(self):
        return f'{self.name}'

class Skill(models.Model):
    LEVEL_TYPES = [
        ('Beginner','Beginner'),
        ('Intermediate','Intermediate'),
        ('Expert','Expert'),
    ]
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_skill',
        null=True,
    )
    skill_name = models.CharField(max_length=100,null=True)
    proficiency_level = models.CharField(choices=LEVEL_TYPES, max_length=30, null=True)

    def __str__(self):
        return f'{self.skill_name}'

class Project(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_project',
        null=True,
    )
    title = models.CharField(max_length=200, null=True)
    description = models.TextField(null=True)
    technology_used = models.CharField(max_length=200, null=True)
    image = models.ImageField(upload_to='project', null=True)
    project_link = models.URLField(null=True)

    def __str__(self):
        return f'{self.title}'

class Experience(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_experience',
        null=True,
    )
    company_name = models.CharField(max_length=200,null=True)
    position = models.CharField(max_length=200,null=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True)
    description = models.TextField(null=True)

    def __str__(self):
        return f'{self.company_name}-{self.position}'

class Education(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_education',
        null=True,
    )
    institute_name = models.CharField(max_length=200,null=True)
    degree = models.CharField(max_length=200,null=True)
    passing_year = models.PositiveIntegerField(null=True)
    result = models.CharField(max_length=50,null=True)

    def __str__(self):
        return f'{self.institute_name}-{self.degree}'