from django.db import models
from utilisateur.models import Utilisateur
from livre.models import Livre
class ChatAI(models.Model):
    titre = models.CharField(
        max_length=100,
        default="Discussion générale"  # Valeur par défaut
    )
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    livre = models.ForeignKey(Livre, on_delete=models.CASCADE)
    date_debut = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "chatai"
    def to_dict(self):
        return {
            'id': self.id,
            'titre': self.titre,
            'utilisateur_id': self.utilisateur.id,
            'livre_id': self.livre.id,
            'utilisateur': f"{self.utilisateur.first_name} {self.utilisateur.last_name}",
            'livre': self.livre.titre,
            'date_debut': self.date_debut.strftime('%Y-%m-%d %H:%M:%S') if self.date_debut else None,
        }


    def serialize_to_json(cls, query):
        return [ChatAI.to_dict() for chatai in query]


class Message(models.Model):
    chat = models.ForeignKey(ChatAI, on_delete=models.CASCADE, related_name='messages')
    sender = models.CharField(max_length=50, choices=[('user', 'User'), ('ai', 'AI')])
    content = models.TextField()
    date_envoye = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table ='Chatmessage'

    def to_dict(self):
        return {
            'id': self.id,
            'chat_id': self.chat.id,
            'sender': self.sender,  # 'user' ou 'ai'
            'content': self.content,
            'date_envoye': self.date_envoye.strftime('%Y-%m-%d %H:%M:%S') if self.date_envoye else None,
        }


    def serialize_to_json(cls, query):
        return [Message.to_dict() for message in query]