from django.contrib import admin
from JobPortal.models import *


admin.site.register([UserProfile, RecruiterProfile, JobseekerProfile, Job, Application])
