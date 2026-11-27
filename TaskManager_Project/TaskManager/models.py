from django.db import models
from django.contrib.auth.models import User

class Task(models.Model):
    PRIORITY_TYPES = [
        ('High','High'),
        ('Medium','Medium'),
        ('Low','Low'),
    ]
    STATUS_TYPES = [
        ('Pending','Pending'),
        ('Completed','Completed'),
    ]
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_task',
        null=True,
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    priority = models.CharField(choices=PRIORITY_TYPES, max_length=30)
    due_date = models.DateField()
    status = models.CharField(choices=STATUS_TYPES, max_length=30, default='Pending')

    def __str__(self):
        return f'{self.title}'
