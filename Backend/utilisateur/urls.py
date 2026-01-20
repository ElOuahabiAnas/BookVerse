
from django.urls import path, include

from .Controller import *

urlpatterns = [
    # Route pour mettre à jour un utilisateur
    path('user/update/',update_user, name='update_user'),

    # Route pour ajouter une demande
    path('request/add/<int:livre_id>/',add_request, name='add_request'),

    # Route pour supprimer une demande
    path('request/delete/<int:demande_id>/',delete_request, name='delete_request'),

    # Route pour obtenir les demandes liées à un livre
    path('requests/book/<int:livre_id>/',get_requests_by_book, name='get_requests_by_book'),

    #affiche detaille d'un user
    path('user/details/', get_user_details, name='get_user_details'),


    #mettre à jour isLinkedToBank lorsqu'un utilisateur connecte son PayPal.
    path('user/link-paypal/', link_paypal, name='link_paypal'),

]