from django.contrib.auth.models import User
from Library.models import *
from django import forms
from django.contrib.auth.forms import UserCreationForm

class RegistrationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ['username','email','password1','password2']

class BookForm(forms.ModelForm):
    class Meta:
        model = Book
        fields = ['title','author','category','isbn','quantity']
