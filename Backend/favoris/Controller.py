from django.core.paginator import Paginator
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from favoris.models import Favoris
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import IsAuthenticated
from livre.models import Livre

# Add to favoris
@api_view(['POST'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def add_to_favoris(request, book_id):
    """
    Add a book to the user's favorites.
    """
    try:
        user_id = request.user.id
        favoris, created = Favoris.objects.get_or_create(
            utilisateur_id=user_id,
            livre_id=book_id
        )
        message = 'Book added to favorites successfully.' if created else 'Book already in favorites.'
        return JsonResponse({'message': message}, status=201)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

# Remove from favoris
@api_view(['DELETE'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def remove_from_favoris(request, book_id):
    """
    Remove a book from the user's favorites.
    """
    try:
        user_id = request.user.id
        deleted_count = Favoris.objects.filter(
            utilisateur_id=user_id,
            livre_id=book_id
        ).delete()

        if deleted_count[0] > 0:
            return JsonResponse({
                'message': 'Book removed from favorites successfully.'
            }, status=200)
        else:
            return JsonResponse({
                'error': 'Book not found in favorites.'
            }, status=404)
    except Exception as e:
        return JsonResponse({
            'error': str(e)
        }, status=500)
# Get favoris with pagination
@api_view(['GET'])
@authentication_classes([JWTAuthentication])
@permission_classes([IsAuthenticated])
def get_favoris(request):
    """
    Retrieve user's favorite books with pagination.
    """
    try:
        # Validate pagination parameters
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))

        user_id = request.user.id
        # Ajout d'un order_by pour éviter le warning
        favoris = Favoris.objects.filter(utilisateur_id=user_id).select_related('livre').order_by('-date_ajout')

        paginator = Paginator(favoris, page_size)
        paginated_favoris = paginator.get_page(page)

        serialized_favoris = [fav.livre.to_dict() for fav in paginated_favoris]

        return JsonResponse({
            'count': paginator.count,
            'num_pages': paginator.num_pages,
            'current_page': page,
            'results': serialized_favoris
        }, status=200)
    except ValueError:
        return JsonResponse({'error': 'Invalid page or page_size'}, status=400)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)