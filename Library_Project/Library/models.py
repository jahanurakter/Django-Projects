from django.db import models
from django.contrib.auth.models import User

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    category = models.CharField(max_length=100)
    isbn = models.CharField(max_length=20)
    quantity = models.PositiveIntegerField()

    def __str__(self):
        return f'{self.title}'

class IssueBook(models.Model):
    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='issue_book',
    )
    member = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='issue_book',
    )
    issue_date = models.DateField(auto_now_add=True)
    return_date = models.DateField(null=True, blank=True)
    fine = models.FloatField(default=0)

    def __str__(self):
        return f'{self.member.username}-{self.book.title}'
