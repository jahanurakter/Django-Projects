from datetime import date, timedelta
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Sum
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.shortcuts import render, redirect, get_object_or_404
from Library.models import *
from Library.forms import *


def login_view(request):
    form_data = AuthenticationForm()
    if request.method == 'POST':
        form_data = AuthenticationForm(request, data = request.POST)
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

    return render(request, 'master/base-form.html',context)

def register_view(request):
    form_data = RegistrationForm()
    if request.method == 'POST':
        form_data = RegistrationForm(request.POST)
        if form_data.is_valid():
            form_data.save()
            return redirect('login_view')

    context = {
        'form_title': 'User Registration Page',
        'form_btn': 'Register',
        'title': 'Register',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def logout_view(request):
    logout(request)
    return redirect('login_view')

@login_required
def dashboard_view(request):
    if request.user.is_staff:
        issue_books = IssueBook.objects.all()
    else:
        issue_books = IssueBook.objects.filter(member = request.user)

    data = issue_books.aggregate(
        total_fine = Sum('fine')
    )
    total_fine = data['total_fine'] or 0

    context = {
        'issue_books': issue_books,
        'total_fine': total_fine,
    }

    return render(request, 'dashboard.html',context)

@login_required
def book_list(request):
    books = Book.objects.all()

    context = {
        'books': books
    }

    return render(request, 'book-list.html',context)

@login_required
def add_book(request):
    if not request.user.is_staff:
        messages.warning(request, 'Only admin can add book')
        return redirect('book_list')

    form_data = BookForm()
    if request.method == 'POST':
        form_data = BookForm(request.POST)
        if form_data.is_valid():
            form_data.save()
            return redirect('book_list')

    context = {
        'form_title': 'Add Book',
        'form_btn': 'Add Book',
        'title': 'Add Book',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def update_book(request, id):
    if not request.user.is_staff:
        messages.warning(request, 'Only admin can update book')
        return redirect('book_list')

    data = get_object_or_404(Book, id=id)

    form_data = BookForm(instance=data)
    if request.method == 'POST':
        form_data = BookForm(request.POST, instance=data)
        if form_data.is_valid():
            form_data.save()
            return redirect('book_list')

    context = {
        'form_title': 'Update Book',
        'form_btn': 'Update Book',
        'title': 'Update Book',
        'form_data': form_data
    }

    return render(request, 'master/base-form.html',context)

@login_required
def delete_book(request, id):
    if not request.user.is_staff:
        messages.warning(request, 'Only admin can delete book')
        return redirect('book_list')

    get_object_or_404(Book, id=id).delete()
    return redirect('book_list')

@login_required
def search_book(request):
    books = Book.objects.all()

    title = request.GET.get('title')
    author = request.GET.get('author')
    category = request.GET.get('category')

    if title:
        books = books.filter(title__icontains=title)
    if author:
        books = books.filter(author__icontains=author)
    if category:
        books = books.filter(category__icontains=category)

    context = {
        'books': books
    }

    return render(request, 'search-book.html',context)

@login_required
def issue_book(request, id):
    book = get_object_or_404(Book, id=id)
    if book.quantity > 0:
        IssueBook.objects.create(book=book, member=request.user)
        book.quantity = book.quantity - 1
        book.save()
        return redirect('dashboard_view')

    messages.warning(request, 'This book is not available')
    return redirect('search_book')

@login_required
def return_book(request, id):
    issue_book = get_object_or_404(IssueBook, id=id)

    if issue_book.return_date is None:
        issue_book.return_date = date.today()
        # 14 days time, 5 taka fine for every late day
        last_date = issue_book.issue_date + timedelta(days=14)
        if issue_book.return_date > last_date:
            late_days = (issue_book.return_date - last_date).days
            issue_book.fine = late_days * 5
        issue_book.save()

        issue_book.book.quantity = issue_book.book.quantity + 1
        issue_book.book.save()

    return redirect('dashboard_view')
