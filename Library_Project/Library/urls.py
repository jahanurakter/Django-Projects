from django.urls import path
from Library.views import *

urlpatterns = [
    path('', login_view, name='login_view'),
    path('register/',register_view, name='register_view'),
    path('logout/',logout_view, name='logout_view'),
    path('dashboard/', dashboard_view, name='dashboard_view'),

    path('book-list/',book_list, name='book_list'),
    path('add-book/',add_book, name='add_book'),
    path('update-book/<str:id>/',update_book, name='update_book'),
    path('delete-book/<str:id>/',delete_book, name='delete_book'),

    path('search-book/',search_book, name='search_book'),
    path('issue-book/<str:id>/',issue_book, name='issue_book'),
    path('return-book/<str:id>/',return_book, name='return_book'),
]
