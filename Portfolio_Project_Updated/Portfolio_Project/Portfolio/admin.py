from django.contrib import admin
from Portfolio.models import *


admin.site.register([Profile, Skill, Project, Experience, Education])