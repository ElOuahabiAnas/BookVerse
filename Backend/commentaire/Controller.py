from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.pagination import PageNumberPagination
import commentaire
from .models import Commentaire
from django.http import HttpResponseNotAllowed
from django.http import JsonResponse
from utilisateur.models import Utilisateur
from livre.models import Livre
from django.http import JsonResponse , QueryDict
import json
def BookComments(request, livre_id):
    """
    Récupérer les commentaires associés à un livre spécifique.
    """
    commentaires = Commentaire.objects.filter(livre=livre_id)  # Filtrer par ID du livre

    if not commentaires.exists():
        # Retourner une erreur si aucun commentaire n'est trouvé
        return JsonResponse(
            {"error": "Aucun commentaire pour ce livre"},
            status=404
        )

    # Retourner les commentaires sérialisés en JSON
    return JsonResponse(
        Commentaire.serialize_to_json(commentaires),  # Appel de la méthode personnalisée
        safe=False,  # Nécessaire pour renvoyer une liste
        status=200
    )

@csrf_exempt
def create_comment(request, livre_id,utilisateur_id):
    if request.method == 'POST':
        try:
            # data = json.loads(request.body)

            # Récupération des données nécessaires
            contenu = request.POST.get('contenu')

            # Validation des données
            if not contenu or not utilisateur_id or not livre_id:
                return JsonResponse({'error': 'Les champs contenu, utilisateur_id et livre_id sont obligatoires.'},
                                    status=400)

            # Vérification de l'existence de l'utilisateur et du livre
            try:
                utilisateur = Utilisateur.objects.get(id=utilisateur_id)
                livre = Livre.objects.get(id=livre_id)
            except (Utilisateur.DoesNotExist, Livre.DoesNotExist):
                return JsonResponse({'error': 'Utilisateur ou livre introuvable.'}, status=404)

            # Création du commentaire
            commentaire = Commentaire.objects.create(
                contenu=contenu,
                utilisateur_id=utilisateur_id,
                livre_id=livre_id
            )

            return JsonResponse({
                'message': 'Commentaire créé avec succès.',


            }, status=201)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'Données JSON invalides.'}, status=400)
    else:
        return JsonResponse({'error': 'Méthode non autorisée.'}, status=405)







def getcomment_byid(request, commentaire_id):
    comment = Commentaire.objects.get(id=commentaire_id)
    return JsonResponse(comment.to_dict(),safe=False, status=200)


from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404




@csrf_exempt
@csrf_exempt
def UpdateComment(request, commentaire_id):
    if request.method != 'PUT':
        return HttpResponseNotAllowed(['PUT'], "Méthode non autorisée.")

    # Récupérer le commentaire existant
    commentaire = get_object_or_404(Commentaire, id=commentaire_id)
    put_data = QueryDict(request.body)
    # Récupérer le contenu depuis les données envoyées
    nouveau_contenu =  put_data.get('contenu') # Compatible avec x-www-form-urlencoded

    if not nouveau_contenu:
        return JsonResponse({"error": "Le champ 'contenu' est requis."}, status=400)

    try:
        # Appel de la méthode `modifier` sur le modèle Commentaire
        commentaire.modifier(nouveau_contenu=nouveau_contenu)

        # Retourner une réponse de succès
        return JsonResponse({"message": "Commentaire mis à jour avec succès."}, status=200)
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)


@csrf_exempt
def DeleteComment(request, commentaire_id):
    if request.method != 'DELETE':
        return HttpResponseNotAllowed(['DELETE'], "Méthode non autorisée.")

        # Récupérer le commentaire ou lever une erreur 404
    commentaire = get_object_or_404(Commentaire, id=commentaire_id)

    # Supprimer le commentaire
    commentaire.delete()

    # Retourner une réponse de succès
    return JsonResponse({"message": "Commentaire supprimé avec succès"}, status=204)
