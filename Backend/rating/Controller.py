from django.http import JsonResponse, HttpResponseNotAllowed, QueryDict
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.fields import to_choices_dict
import json
from .models import Rating
from .import serializer


@csrf_exempt
def get_rating(request, rating_id):
    """
    Récupérer une évaluation (rating) spécifique par son ID.
    """
    rating = get_object_or_404(Rating, id=rating_id)
    data = rating.to_dict() ;
    return JsonResponse(data, safe=False, status=200)





""""@csrf_exempt
def UpdateRating(request, rating_id):
    # Vérifiez que la méthode est PUT
    if request.method != 'PUT':
        return JsonResponse({"error": "Méthode non autorisée. Utilisez PUT."}, status=405)

    # Récupérer l'objet Rating
    rating = get_object_or_404(Rating, id=rating_id)

    # Vérifier le type de contenu et récupérer les données
    if request.content_type == 'application/json':
        try:
            data = json.loads(request.body)
            print("Données JSON analysées :", data)
            note = data.get('note')  # Récupérer la valeur de `note`
        except json.JSONDecodeError:
            return JsonResponse({"error": "JSON mal formé."}, status=400)
    elif request.content_type == 'application/x-www-form-urlencoded':
        print("Données form-urlencoded reçues :", request.POST)
        note = request.POST.get('note')  # Récupérer la valeur de `note`
    else:

        return JsonResponse({"error": "Type de contenu non supporté."}, status=400)

    # Vérifier si la note est fournie
    if note is None:
        return JsonResponse({"error": "Le champ 'note' est requis."}, status=400)

    # Convertir la note en entier
    try:
        note = int(note)
    except ValueError:
        return JsonResponse({"error": "Le champ 'note' doit être un entier valide."}, status=400)

    # Mettre à jour le champ `note`
    rating.note = note
    rating.save()

    # Retourner une réponse de succès
    return JsonResponse({
        "id": rating.id,
        "note": rating.note,
    }, status=200) """
@csrf_exempt
def UpdateRating(request, rating_id):
    if request.method != 'PUT':
        return HttpResponseNotAllowed(['PUT'], "Méthode non autorisée.")

    # Récupérer le commentaire existant
    rating= get_object_or_404(Rating, id=rating_id)
    put_data = QueryDict(request.body)
    # Récupérer le contenu depuis les données envoyées
    nouvelle_note =  put_data.get('note') # Compatible avec x-www-form-urlencoded

    if not nouvelle_note:
        return JsonResponse({"error": "Le champ 'note' est requis."}, status=400)

    try:
        # Appel de la méthode `modifier` sur le modèle Commentaire
        rating.modifier(nouvelle_note=nouvelle_note)

        # Retourner une réponse de succès
        return JsonResponse({"message": "Note mis à jour avec succès."}, status=200)
    except ValueError as e:
        return JsonResponse({"error": str(e)}, status=400)



@csrf_exempt
def DeleteRating(request,rating_id):
   if request.method == 'DELETE':
    rating = get_object_or_404(Rating, id = rating_id)

    rating.delete()
    return JsonResponse(
        {"message": "Évaluation supprimée avec succès"},
        status=204,
    )


@csrf_exempt
def BookRatings(request, livre_id):
    """
    Récupérer toutes les évaluations associées à un livre spécifique.
    """
    ratings = Rating.objects.filter(livre_id=livre_id)
    if not ratings.exists():
        return JsonResponse(
            {"message": "Aucun rating trouvé pour ce livre."},
            status=status.HTTP_404_NOT_FOUND,
        )
    data = Rating.serialize_to_json(ratings)
    return JsonResponse(data, safe=False, status=status.HTTP_200_OK)




