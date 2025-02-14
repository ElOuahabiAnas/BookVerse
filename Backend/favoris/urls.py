
from django.urls import path, include
from django.urls import path
from .Controller import add_to_favoris, remove_from_favoris, get_favoris

urlpatterns = [
    path('', get_favoris, name='get_favoris'),
    path('add/<int:book_id>/', add_to_favoris, name='add_to_favoris'),
    path('remove/<int:book_id>/', remove_from_favoris, name='remove_from_favoris'),
]
