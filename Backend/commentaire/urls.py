

from django.urls import path, include
from . import Controller
from .Controller import *

urlpatterns = [

    path('BookComments/<int:livre_id>', BookComments, name='get_all_commentaires_by_livre'),
    path('create_comment/<int:livre_id>/<int:utilisateur_id>', create_comment , name='create_commentaire_by_livre'),


    path('Comment/<int:commentaire_id>', getcomment_byid, name='get_commentaire_by_id'),
    path('UpdateComment/<int:commentaire_id>', UpdateComment, name='update_commentaire'),
    path('DeleteComment/<int:commentaire_id>', DeleteComment, name='delete_commentaire'),
]
