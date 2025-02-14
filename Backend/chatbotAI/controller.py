from .models import *
from django.http import JsonResponse
from django.conf import settings
from django.http import JsonResponse
from .models import ChatAI
from django.views.decorators.csrf import csrf_exempt
import json
import requests


@csrf_exempt
def create_chat(request):
    if request.method == 'POST':
        try:
            # Parse les données JSON envoyées dans la requête
            data = json.loads(request.body)

            # Récupère les champs nécessaires
            utilisateur_id = data.get('utilisateur_id')
            livre_id = data.get('livre_id')
            titre = data.get('titre', 'Discussion générale')  # Valeur par défaut

            # Vérification de l'existence de l'utilisateur et du livre
            try:
                utilisateur = Utilisateur.objects.get(id=utilisateur_id)
                livre = Livre.objects.get(id=livre_id)
            except Utilisateur.DoesNotExist:
                return JsonResponse({'error': 'Utilisateur introuvable.'}, status=404)
            except Livre.DoesNotExist:
                return JsonResponse({'error': 'Livre introuvable.'}, status=404)

            # Création du chat
            chat = ChatAI.objects.create(
                utilisateur=utilisateur,
                livre=livre,
                titre=titre
            )

            # Retourne le chat créé
            return JsonResponse({'message': 'Chat crée avec succès !! '}, status=201)

        except json.JSONDecodeError:
            return JsonResponse({'error': 'Données JSON invalides.'}, status=400)
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)
    else:
        return JsonResponse({'error': 'Méthode non autorisée.'}, status=405)



def Chatgroq(request, chat_id):
    import logging
    logger = logging.getLogger(__name__)
    logger.info(f"Requête POST reçue avec chat_id: {chat_id}")

    try:
        # Récupérer le chat et le titre du livre associé
        chat = ChatAI.objects.get(id=chat_id)
        livre = chat.livre
        titre_livre = livre.titre if livre else "Titre inconnu"

        # Configuration de l'API Groq
        api_key = getattr(settings, "GROQ_API_KEY", None)
        if not api_key:
            return JsonResponse({"error": "La clé API pour Groq n'est pas configurée."}, status=500)

        url = "https://api.groq.com/openai/v1/chat/completions"

        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }

        # Récupérer le message utilisateur
        try:
            body = json.loads(request.body)
            message_utilisateur = body.get("message", "")
        except json.JSONDecodeError:
            return JsonResponse({"error": "Le corps de la requête doit être en JSON valide."}, status=400)

        if not message_utilisateur:
            return JsonResponse({"error": "Le message est vide."}, status=400)

        # Préparer le payload avec le message utilisateur et le titre du livre
        payload = {
            "model": "llama3-8b-8192",  # Adaptez au modèle que vous utilisez (disponible dans leur doc ou console)
            "messages": [
                {"role": "user", "content": f"{message_utilisateur} (Livre: {titre_livre})"}
            ],
            "temperature": 0.7,
        }

        # Envoi de la requête à Groq
        response = requests.post(url, headers=headers, json=payload)
        response.raise_for_status()
        data = response.json()

        # Extraire la réponse de l'IA
        reponse_ai = data.get("choices", [{}])[0].get("message", {}).get("content", "Pas de réponse de l'IA.")

        # Sauvegarder le message utilisateur dans la base de données
        Message.objects.create(
            chat_id=chat_id,
            sender="user",
            content=message_utilisateur,
        )

        # Sauvegarder la réponse de l'IA dans la base de données
        Message.objects.create(
            chat_id=chat_id,
            sender="ai",
            content=reponse_ai,
        )

        # Retourner la réponse
        return JsonResponse({"response": reponse_ai}, safe=False)

    except ChatAI.DoesNotExist:

        return JsonResponse({"error": "Chat introuvable."}, status=404)

    except requests.exceptions.RequestException as e:
        return JsonResponse({"error": f"Erreur lors de l'appel à Groq: {str(e)}"}, status=500)

    except Exception as e:
        return JsonResponse({"error": f"Erreur inattendue: {str(e)}"}, status=500)
def chats_for_user_and_book(request, utilisateur_id, livre_id):
    try:
        # Récupérer les chats
        chats = ChatAI.objects.filter(utilisateur_id=utilisateur_id, livre_id=livre_id)

        # Si aucun chat n'existe, retournez une réponse vide
        if not chats.exists():
            return JsonResponse({'chats': []}, safe=False)

        # Sérialiser les données
        chats_data = [chat.to_dict() for chat in chats]

        # Retourner les données sous forme de JSON
        return JsonResponse({'chats': chats_data}, safe=False)

    except Exception as e:
        # Retourner l'erreur pour le diagnostic
        return JsonResponse({'error': str(e)}, status=500)


from django.http import JsonResponse
from .models import Message

def get_messages_for_chat(request, chat_id):
    try:
        # Récupérer les messages associés à un chat spécifique
        messages = Message.objects.filter(chat_id=chat_id)

        # Si aucun message n'existe, retourner une réponse vide
        if not messages.exists():
            return JsonResponse(data={'messages': []}, safe=False)

        # Sérialiser les données des messages
        messages_data = [message.to_dict() for message in messages]

        # Retourner les données sous forme de JSON
        return JsonResponse(data={'messages': messages_data}, safe=False)

    except Exception as e:
        # Retourner l'erreur pour le diagnostic
        return JsonResponse(data={'error': str(e)}, status=500)