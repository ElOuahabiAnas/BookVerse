from django.shortcuts import render

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Utilisateur, Demande
import json



# Modifier un utilisateur

#___________________________it's done

@csrf_exempt
@require_http_methods(["POST"])
def update_user(request):
    try:
        user_id = request.user.id
        user = Utilisateur.objects.get(id=user_id)
        data = json.loads(request.body)
        for key, value in data.items():
            setattr(user, key, value)
        user.save()
        return JsonResponse(user.to_dict(), status=200)
    except Utilisateur.DoesNotExist:
        return JsonResponse({'error': 'Utilisateur non trouvé'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


# Ajouter une demande
#___________________________it's done
def add_request(request,livre_id):
    try:

        utilisateur_id = request.user.id


        if not utilisateur_id or not livre_id:
            return JsonResponse({'error': 'utilisateur_id et livre_id sont requis'}, status=400)

        Demande.objects.create(utilisateur_id=utilisateur_id, livre_id=livre_id)
        return JsonResponse({'msg': "done"}, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# Supprimer une demande
# _________________________________________it's done
@csrf_exempt
@require_http_methods(["DELETE"])
def delete_request(request, demande_id):
    try:
        demande = Demande.objects.get(id=demande_id)
        demande.delete()  # Supprimer la demande
        return JsonResponse({'message': 'Demande supprimée avec succès'}, status=204)
    except Demande.DoesNotExist:
        return JsonResponse({'error': 'Demande non trouvée'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# Sélectionner les demandes d'un livre

#___________________________it's done

@require_http_methods(["GET"])
def get_requests_by_book(request, livre_id):
    try:
        demandes = Demande.objects.filter(livre_id=livre_id)
        return JsonResponse(
            Demande.serialize_to_json(demandes),
            safe=False,
            status=200
        )
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)



from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import Utilisateur

@require_http_methods(["GET"])
def get_user_details(request):
    """
    Récupérer les détails de l'utilisateur connecté.
    """
    try:
        user_id = request.user.id
        user = Utilisateur.objects.get(id=user_id)
        return JsonResponse(user.to_dict(), status=200)
    except Utilisateur.DoesNotExist:
        return JsonResponse({'error': 'Utilisateur non trouvé'}, status=404)


@csrf_exempt
@require_http_methods(["POST"])
def link_paypal(request):
    """
    Lier le compte de l'utilisateur à PayPal.
    """
    try:
        user_id = request.user.id
        user = Utilisateur.objects.get(id=user_id)

        data = json.loads(request.body)
        paypal_email = data.get('email')

        if not paypal_email:
            return JsonResponse({'error': 'L\'adresse PayPal est requise.'}, status=400)

        # Simuler une validation PayPal (vous pouvez intégrer l'API PayPal ici)
        print(f"Validation du compte PayPal pour {paypal_email}")

        # Mettre à jour le champ isLinkedToBank
        user.isLinkedToBank = True
        user.save()

        return JsonResponse({'message': 'Compte PayPal lié avec succès.'}, status=200)

    except Utilisateur.DoesNotExist:
        return JsonResponse({'error': 'Utilisateur non trouvé.'}, status=404)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
