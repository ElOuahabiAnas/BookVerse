from django.urls import path
from .models import *
from .controller import *

urlpatterns = [
path('<int:utilisateur_id>/<int:livre_id>', chats_for_user_and_book , name='user_book_chats'),
path('chat_messages/<int:chat_id>', get_messages_for_chat , name='chats_messages'),
path('create_chat', create_chat , name='createchat'),
path('groq/<int:chat_id>', Chatgroq, name='createchat'),


 ]