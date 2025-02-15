import os
import json
import shutil

from django.core.exceptions import ObjectDoesNotExist
from django.core.paginator import Paginator, PageNotAnInteger, EmptyPage
from django.http import JsonResponse
from django.db.models import Count, Q
from django.views.decorators.http import require_POST, require_GET, require_http_methods

from livre.models import Livre, LivrePhysique, LivreNumerique, Category, LivreCategory
from favoris.models import Favoris
from transaction.models import Transaction
from notification.Controller import notify_users_on_stock_update,notify_author_on_stock_empty

from django.conf import settings
import openai

# --- CRUD for Book ---

def remove_files(folder_path):
    """
    Remove redundant files in a folder, keeping only the specified file.
    """
    if os.path.exists(folder_path):
        for file_name in os.listdir(folder_path):
            file_path = os.path.join(folder_path, file_name)
            os.remove(file_path)

@require_POST
def create_book(request):
    try:
        # Extract data from the request
        titre = request.POST.get('titre')
        auteur = request.POST.get('auteur')
        couverture_path = request.FILES.get('couverture_path')  # Image for physical edition
        est_disponible = request.POST.get('est_disponible', False)
        utilisateur_id = request.POST.get('utilisateur_id')
        type = request.POST.get('type')
        serialized_book = {}
        book_physique = None
        book_numerique = None

        livre = Livre.objects.create(
            titre=titre,
            couverture_path=couverture_path,
            auteur=auteur,
            est_disponible=est_disponible,
            utilisateur_id=utilisateur_id,
            type=type,
        )
        dest_path = f"media/images/book_{livre.id}/"
        serialized_book.update(livre.to_dict())
        # Handle optional physical edition
        if 'physical' in request.POST:
            physical_data = json.loads(request.POST.get('physical'))
            remove_files(dest_path)
            book_physique = LivrePhysique.objects.create(
                livre_ptr_id=livre.id,
                titre=titre,
                couverture_path=couverture_path,
                auteur=auteur,
                est_disponible=est_disponible,
                utilisateur_id=utilisateur_id,
                dimensions=physical_data.get('dimensions'),
                poids=physical_data.get('poids'),
                stock_vente=physical_data.get('stock_vente', 0),
                prix_vente=physical_data.get('prix_vente', 0),
                prix_emprunt_par_jour=physical_data.get('prix_emprunt_par_jour', 0),
                taux_amende=physical_data.get('taux_amende', 0),
                vendus=physical_data.get('vendus', 0),
                empruntes=physical_data.get('empruntes', 0),
                type = type
            )
            # if couverture_path:
            #     # Delete the old file before saving the new one
            #     if livre.couverture_path == book_physique.couverture_path:
            #         book_physique.couverture_path.delete(save=False)
            #     book_physique.save()

        # Handle optional digital edition
        if 'digital' in request.POST:
            digital_data = json.loads(request.POST.get('digital'))
            file_path = request.FILES.get('path_livre_pdf')# File for digital edition
            remove_files(dest_path)
            book_numerique = LivreNumerique.objects.create(
                livre_ptr_id=livre.id,
                titre=titre,
                couverture_path=couverture_path,
                auteur=auteur,
                est_disponible=est_disponible,
                utilisateur_id=utilisateur_id,
                path_livre_pdf=file_path,
                prix_vente=digital_data.get('prix_vente', 0),
                type=type
            )
            # if couverture_path:
            #     # Delete the old file before saving the new one
            #     if livre.couverture_path == book_numerique.couverture_path:
            #         book_physique.couverture_path.delete(save=False)
            #     book_numerique.save()
            book_numerique.sauvegarder_mots_cles()
        # Check if at least one edition is provided
        if not book_physique and not book_numerique:
            return JsonResponse({'message': 'No Book Version is provided'}, status=400)

        # Combine data from both versions
        if book_physique:
            serialized_book.update({'physical': book_physique.to_dict()})
        if book_numerique:
            serialized_book.update({'digital': book_numerique.to_dict()})

        remove_files(f"media/images/book_temp/")

        return JsonResponse({'message': 'Book created successfully', 'book': serialized_book}, status=201)

    except (json.JSONDecodeError, KeyError) as e:
        return JsonResponse({'error': f'Invalid input: {str(e)}'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)

@require_GET
def get_all_books(request):
    """
    Retrieve all books with their editions and pagination.
    """
    books = Livre.objects.all()
    serialized_books = []

    for book in books:
        # Convert the book to a dictionary
        book_dict = book.to_dict()

        # Récupérer la catégorie du livre (une seule si relation est Many-to-Many avec une seule association)
        category = LivreCategory.objects.filter(livre=book).select_related('category').first()
        book_dict['categorie'] = category.category.nom if category else None

        # Vérification de l'édition physique
        physical_book = LivrePhysique.objects.filter(livre_ptr=book).first()
        if physical_book:
            book_dict['prix_physique'] = str(physical_book.prix_vente)
            book_dict['stock_physique'] = physical_book.stock_vente
        else:
            book_dict['prix_physique'] = None
            book_dict['stock_physique'] = 0

        # Vérification de l'édition numérique
        digital_book = LivreNumerique.objects.filter(livre_ptr=book).first()
        if digital_book:
            book_dict['prix_numerique'] = str(digital_book.prix_vente)
        else:
            book_dict['prix_numerique'] = None

        # Ajouter le livre sérialisé à la liste
        serialized_books.append(book_dict)

    return JsonResponse({'results': serialized_books}, status=200)

@require_GET
def get_all_articles(request):
    """
    Retrieve all books with their editions and pagination.
    """
    books = Livre.objects.filter(type='article')

    serialized_books = []

    for book in books:
        # Convert the book to a dictionary
        book_dict = book.to_dict()

        # Récupérer la catégorie du livre (une seule si relation est Many-to-Many avec une seule association)
        category = LivreCategory.objects.filter(livre=book).select_related('category').first()
        book_dict['categorie'] = category.category.nom if category else None

        # Vérification de l'édition physique
        physical_book = LivrePhysique.objects.filter(livre_ptr=book).first()
        if physical_book:
            book_dict['prix_physique'] = str(physical_book.prix_vente)
            book_dict['stock_physique'] = physical_book.stock_vente
        else:
            book_dict['prix_physique'] = None
            book_dict['stock_physique'] = 0

        # Vérification de l'édition numérique
        digital_book = LivreNumerique.objects.filter(livre_ptr=book).first()
        if digital_book:
            book_dict['prix_numerique'] = str(digital_book.prix_vente)
        else:
            book_dict['prix_numerique'] = None

        # Ajouter le livre sérialisé à la liste
        serialized_books.append(book_dict)

    return JsonResponse({'results': serialized_books}, status=200)


@require_GET
def get_book_by_id(request, book_id):
    """
    Retrieve a book by its ID.
    """
    try:
        book = Livre.objects.get(id=book_id)
        book_dict = book.to_dict()
        book_dict['physical'] = LivrePhysique.objects.filter(livre_ptr=book).exists()
        book_dict['digital'] = LivreNumerique.objects.filter(livre_ptr=book).exists()
        return JsonResponse(book_dict, safe=False)
    except Livre.DoesNotExist:
        return JsonResponse({'error': 'Book not found'}, status=404)

@require_GET
def get_physical_book_by_id(request, book_id):
    """
    Retrieve a physical book by its ID.
    """
    try:
        book = LivrePhysique.objects.get(livre_ptr_id=book_id)
        return JsonResponse(book.to_dict(), safe=False, status=200)
    except LivrePhysique.DoesNotExist:
        return JsonResponse({'error': 'Physical book not found'}, status=404)

@require_GET
def get_digital_book_by_id(request, book_id):
    """
    Retrieve a book by its ID.
    """
    try:
        book = LivreNumerique.objects.get(id=book_id).to_dict()
        return JsonResponse(book, safe=False)
    except LivreNumerique.DoesNotExist:
        return JsonResponse({'error': 'Digital book not found'}, status=400)

@require_GET
def get_books_of_user(request):
    """
    Retrieve a book by its ID.
    """
    # user_id=request.user.id
    user_id = 2
    books = Livre.objects.filter(utilisateur_id=user_id)
    page = request.GET.get('page', 1)
    page_size = request.GET.get('page_size', 10)

    try:
        page = int(page)
        page_size = int(page_size)
    except ValueError:
        return JsonResponse({'error': 'Invalid page or page_size'}, status=400)

    paginator = Paginator(books, page_size)
    paginated_books = paginator.get_page(page)

    serialized_books = []
    for book in paginated_books:
        book_dict = book.to_dict()
        book_dict['physical'] = LivrePhysique.objects.filter(livre_ptr=book).exists()
        book_dict['digital'] = LivreNumerique.objects.filter(livre_ptr=book).exists()
        serialized_books.append(book_dict)

    return JsonResponse({
        'count': paginator.count,
        'num_pages': paginator.num_pages,
        'current_page': page,
        'results': serialized_books
    }, status=200)

@require_GET
def get_physical_books_of_user(request):
    """
    Retrieve all digital books of a user.
    """
    # user_id = request.user.id  # Uncomment this for authenticated users
    user_id = 3  # Temporary user_id for testing

    books = LivrePhysique.objects.filter(utilisateur_id=user_id)
    page = request.GET.get('page', 1)
    page_size = request.GET.get('page_size', 10)

    try:
        page = int(page)
        page_size = int(page_size)
    except ValueError:
        return JsonResponse({'error': 'Invalid page or page_size'}, status=400)

    paginator = Paginator(books, page_size)
    paginated_books = paginator.get_page(page)

    serialized_books = []
    for book in paginated_books:
        book_dict = book.to_dict()
        book_dict['physical'] = LivrePhysique.objects.filter(livre_ptr=book).exists()
        book_dict['digital'] = LivreNumerique.objects.filter(livre_ptr=book).exists()
        serialized_books.append(book_dict)

    return JsonResponse({
        'count': paginator.count,
        'num_pages': paginator.num_pages,
        'current_page': page,
        'results': serialized_books
    }, status=200)

@require_GET
def get_digital_books_of_user(request):
    """
    Retrieve all digital books of a user.
    """
    # user_id = request.user.id  # Uncomment this for authenticated users
    user_id = 3  # Temporary user_id for testing

    books = LivreNumerique.objects.filter(utilisateur_id=user_id)
    page = request.GET.get('page', 1)
    page_size = request.GET.get('page_size', 10)

    try:
        page = int(page)
        page_size = int(page_size)
    except ValueError:
        return JsonResponse({'error': 'Invalid page or page_size'}, status=400)

    paginator = Paginator(books, page_size)
    paginated_books = paginator.get_page(page)

    serialized_books = []
    for book in paginated_books:
        book_dict = book.to_dict()
        book_dict['physical'] = LivrePhysique.objects.filter(livre_ptr=book).exists()
        book_dict['digital'] = LivreNumerique.objects.filter(livre_ptr=book).exists()
        serialized_books.append(book_dict)

    return JsonResponse({
        'count': paginator.count,
        'num_pages': paginator.num_pages,
        'current_page': page,
        'results': serialized_books
    }, status=200)

@require_http_methods(['POST'])
def update_book(request, book_id):
    """
    Update an existing book with optional fields, including the cover image.
    """
    try:
        # Retrieve the book instance
        book = Livre.objects.get(id=book_id)

        # Update text fields if provided
        titre = request.POST.get('titre', book.titre)
        auteur = request.POST.get('auteur', book.auteur)
        est_disponible = request.POST.get('est_disponible', book.est_disponible)

        # Check for an uploaded image file
        couverture_path = request.FILES.get('couverture_path')
        if couverture_path:
            # Delete the old file before saving the new one
            if book.couverture_path:
                book.couverture_path.delete(save=False)
            book.couverture_path = couverture_path

        # Update book fields
        book.titre = titre
        book.auteur = auteur
        book.est_disponible = est_disponible
        book.save()

        # Return success response with updated book details
        return JsonResponse(
            {'message': 'Book updated successfully', 'book': book.to_dict()},
            safe=False,
            status=200
        )
    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Book not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)

@require_http_methods(['POST'])
def update_book_physique(request, book_id):
    """
    Update a book and its optional editions. Skip fields set to null or not provided.
    """
    try:
        data = json.loads(request.body)
        # book = LivrePhysique.objects.filter(livre_ptr_id=book_id).update(**data)
        book = LivrePhysique.objects.get(id=book_id)

        old_stock_emprunt = book.stock_emprunt
        old_stock_vente = book.stock_vente

        # Update the book fields dynamically
        for key, value in data.items():
            setattr(book, key, value)

        book.save()

        if 'stock_emprunt' in data and old_stock_emprunt == 0 and data.get('stock_emprunt') > 0:
            notify_users_on_stock_update(book_id, 'emprunt')
        if 'stock_vente' in data and old_stock_vente == 0 and data.get('stock_vente') > 0:
            notify_users_on_stock_update(book_id, 'vente')

        return JsonResponse({'message': 'Book updated successfully', 'book':book.to_dict()},safe=False, status=200)
    except LivrePhysique.DoesNotExist:
        return JsonResponse({'error': 'Book not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)

@require_http_methods(['POST'])
def update_book_numerique(request, book_id):
    """
    Update a digital book. Skip fields set to null or not provided.
    """
    try:
        # Fetch the book instance
        book = LivreNumerique.objects.get(livre_ptr_id=book_id)

        # Handle text fields
        prix_vente = request.POST.get('prix_vente', book.prix_vente)

        # Handle file uploads
        path_livre_pdf = request.FILES.get('path_livre_pdf')
        if path_livre_pdf:
            # Delete the old file before saving the new one
            if book.path_livre_pdf:
                book.path_livre_pdf.delete(save=False)
            book.path_livre_pdf = path_livre_pdf

        # Update book fields
        book.prix_vente = prix_vente
        book.save()

        return JsonResponse({'message': 'Book updated successfully', 'book': book.to_dict()}, status=200)

    except ObjectDoesNotExist:
        return JsonResponse({'error': 'Digital book not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)

@require_http_methods(['DELETE'])
def delete_book(request, book_id):
    """
    Delete a book and its optional editions.
    """
    try:
        images_folder = f"media/images/book_{book_id}"
        pdf_folder = f"media/livres_pdf/book_{book_id}"
        user_id = request.user.id
        # Get the parent book instance
        book = Livre.objects.get(id=book_id).delete()

        if LivrePhysique.objects.filter(livre_ptr_id=book_id).exists():
            LivrePhysique.objects.filter(livre_ptr_id=book_id).delete()
        if LivreNumerique.objects.filter(livre_ptr_id=book_id).exists():
            LivreNumerique.objects.filter(livre_ptr_id=book_id).delete()

        if os.path.exists(images_folder):
            shutil.rmtree(images_folder)
        if os.path.exists(pdf_folder):
            shutil.rmtree(pdf_folder)

        return JsonResponse({'message': 'Book and its editions deleted successfully'}, status=200)

    except Livre.DoesNotExist:
        return JsonResponse({'error': 'Book not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)

@require_POST
def create_physical_book(request,book_id):
    """
    Create a new physical book.
    """
    try:
        if LivrePhysique.objects.filter(livre_ptr_id=book_id).exists():
            return JsonResponse({'error': 'Physical version of this book already exists'}, status=400)

        book = Livre.objects.get(id=book_id)
        # dest_path = f"media/images/book_{book.id}/"
        # remove_files(dest_path)
        book = LivrePhysique.objects.create(
            livre_ptr_id=book_id,
            titre=book.titre,
            couverture_path=book.couverture_path,
            auteur=book.auteur,
            est_disponible=book.est_disponible,
            utilisateur_id=book.utilisateur_id,
            dimensions=request.POST.get('dimensions', 0),
            poids=request.POST.get('poids', 0),
            stock_vente=request.POST.get('stock_vente', 0),  # Default stock to 0 if not provided
            stock_emprunt=request.POST.get('stock_emprunt', 0),
            prix_vente=request.POST.get('prix_vente', 0),
            prix_emprunt_par_jour=request.POST.get('prix_emprunt_par_jour', 0),
            taux_amende=request.POST.get('taux_amende', 0),
            vendus=request.POST.get('vendus', 0),
            empruntes=request.POST.get('empruntes', 0)
        )
        return JsonResponse({'message': 'Physical book created successfully', 'book': book.to_dict()}, status=201)
    except (json.JSONDecodeError, KeyError) as e:
        return JsonResponse({'error': f'Invalid input: {str(e)}'}, status=400)

@require_POST
def create_digital_book(request,book_id):
    """
    Create a new digital book.
    """
    try:
        if LivreNumerique.objects.filter(livre_ptr_id=book_id).exists():
            return JsonResponse({'error': 'Digital version of this book already exists'}, status=400)

        book = Livre.objects.get(id=book_id)
        book = LivreNumerique.objects.create(
            livre_ptr_id=book_id,
            titre=book.titre,
            couverture_path=book.couverture_path,
            auteur=book.auteur,
            est_disponible=book.est_disponible,
            utilisateur_id=book.utilisateur_id,
            path_livre_pdf=request.FILES.get('path_livre_pdf'),  # Path to the digital file
            prix_vente=request.POST.get('prix_vente', 0)
        )
        return JsonResponse({'message': 'Digital book created successfully', 'book': book.to_dict()}, status=201)
    except (json.JSONDecodeError, KeyError) as e:
        return JsonResponse({'error': f'Invalid input: {str(e)}'}, status=400)

# # --- Stock Management ---
# @require_http_methods(['POST'])
# def increment_stock(request, book_id, stock_type, increment_by):
#     """
#     Increment the stock of a physical book by a specified amount and notify users.
#     """
#     try:
#         increment_by = int(increment_by)  # Ensure increment_by is an integer
#         if increment_by <= 0:
#             return JsonResponse({'message': 'Increment value must be greater than zero'}, status=400)
#         # Fetch the book
#         book = LivrePhysique.objects.get(livre_ptr_id=book_id)
#
#         # Update stock based on type
#         if stock_type == 'achat':
#             book.stock_vente += increment_by
#             if book.stock_vente == increment_by:  # Notify users when stock becomes available
#                 notify_users_on_stock_update(book.id, 'achat')
#         elif stock_type == 'emprunt':
#             book.stock_emprunt += increment_by
#             if book.stock_emprunt == increment_by:
#                 notify_users_on_stock_update(book.id, 'emprunt')
#         else:
#             return JsonResponse({'message': 'Invalid stock type'}, status=400)
#
#         book.save()
#         return JsonResponse({'message': f'Stock incremented by {increment_by} successfully'}, status=200)
#
#     except ValueError:
#         return JsonResponse({'error': 'Increment value must be an integer'}, status=400)
#     except LivrePhysique.DoesNotExist:
#         return JsonResponse({'error': 'Book not found'}, status=404)
#    ---------------------------------------------------------------------------------
#    ---------------------------------------------------------------------------------
#    ---------------------------------------------------------------------------------
@require_http_methods(['DELETE'])
def delete_book_numerique(request, book_id):
    try:
        book = LivreNumerique.objects.get(livre_ptr_id=book_id)
        pdf_folder = f"media/livres_pdf/book_{book_id}"

        if LivreNumerique.objects.filter(livre_ptr_id=book_id).exists():
            LivreNumerique.objects.filter(livre_ptr_id=book_id).delete()

        if os.path.exists(pdf_folder):
            shutil.rmtree(pdf_folder)

        return JsonResponse({'message': 'Digital book deleted successfully', 'book':book.to_dict()}, status=200)
    except Livre.DoesNotExist:
        return JsonResponse({'error': 'Book not found'}, status=404)
    except LivreNumerique.DoesNotExist:
        return JsonResponse({'error': 'Digital book not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)

@require_http_methods(['DELETE'])
def delete_book_physique(request, book_id):
    try:
        book = LivrePhysique.objects.get(livre_ptr_id=book_id)
        if LivrePhysique.objects.filter(livre_ptr_id=book_id).exists():
            LivrePhysique.objects.filter(livre_ptr_id=book_id).delete()

        return JsonResponse({'message': 'Pysical book deleted successfully', 'book': book.to_dict()}, status=200)
    except Livre.DoesNotExist:
        return JsonResponse({'error': 'Book not found'}, status=404)
    except LivrePhysique.DoesNotExist:
        return JsonResponse({'error': 'Pysical book not found'}, status=404)
    except Exception as e:
        return JsonResponse({'error': f'Unexpected error: {str(e)}'}, status=500)
#    ---------------------------------------------------------------------------------
#    ---------------------------------------------------------------------------------
#    ---------------------------------------------------------------------------------
# --- Category Management ---

@require_GET
def get_books_by_category(request, category_id):
    books = Livre.objects.filter(livrecategory__category_id=category_id)
    page = request.GET.get('page', 1)
    page_size = request.GET.get('page_size', 10)
    paginator = Paginator(books, page_size)
    paginated_books = paginator.get_page(page)
    serialized_books = [book.to_dict() for book in paginated_books]
    return JsonResponse({
        'count': paginator.count,
        'num_pages': paginator.num_pages,
        'results': serialized_books,
    }, status=200)

@require_GET
def get_all_categories(request):
    try:
        categories = Category.objects.all()
        serialized_categories = [category.to_dict() for category in categories]
        return JsonResponse({'result': serialized_categories}, status=200)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

@require_POST
def add_book_to_category(request, book_id, category_id):
    try:
        book = Livre.objects.get(id=book_id)
        category = Category.objects.get(id=category_id)
        LivreCategory.objects.create(livre=book, category=category)
        return JsonResponse({'message': f"Book '{book.titre}' added to category '{category.nom}'."}, status=201)
    except (Livre.DoesNotExist, Category.DoesNotExist):
        return JsonResponse({'error': 'Book or Category not found'}, status=404)

@require_http_methods(['DELETE'])
def remove_book_from_category(request, book_id, category_id):
    try:
        book = Livre.objects.get(id=book_id)
        category = Category.objects.get(id=category_id)
        LivreCategory.objects.filter(livre=book, category=category).delete()
        return JsonResponse({'message': f"Book '{book.titre}' removed from category '{category.nom}'."}, status=201)
    except (Livre.DoesNotExist, Category.DoesNotExist):
        return JsonResponse({'error': 'Book or Category not found'}, status=404)

# --- Recommendations ---
@require_GET
def recommend_books(request):
    # user_id = request.user.id
    user_id = 2
    favorites = Favoris.objects.filter(utilisateur_id=user_id).values_list('livre_id', flat=True)
    transactions = Transaction.objects.filter(utilisateur_id=user_id).values_list('livre_id', flat=True)
    consulted_books = set(favorites).union(set(transactions))
    categories = LivreCategory.objects.filter(livre_id__in=consulted_books).values_list('category_id', flat=True)
    recommendations = Livre.objects.filter(
        livrecategory__category_id__in=categories
    ).exclude(id__in=consulted_books).annotate(recommendation_score=Count('id')).order_by('-recommendation_score')

    try:
        page = int(request.GET.get('page', 1))
        page_size = int(request.GET.get('page_size', 10))
        paginator = Paginator(recommendations, page_size)
        paginated_recommendations = paginator.get_page(page)
    except ValueError:
        return JsonResponse({'error': 'Invalid Page Value'}, status=404)

    serialized_recommendations = []
    for recommendation in paginated_recommendations:
        recommendation_dict = recommendation.to_dict()
        recommendation_dict['physical'] = True if LivrePhysique.objects.filter(livre_ptr=recommendation).exists() else False
        recommendation_dict['digital'] = True if LivreNumerique.objects.filter(livre_ptr=recommendation).exists() else False
        recommendation_dict['categories'] = list(LivreCategory.objects.filter(livre_id=recommendation.id).values_list('category__nom', flat=True))
        serialized_recommendations.append(recommendation_dict)

    return JsonResponse({
        'favorites/transactions': f"{set(favorites)} + {set(transactions)}",
        'result': {
            'current_page': page,
            'total_pages': paginator.num_pages,
            'total_items': paginator.count,
            'recommendations': serialized_recommendations
        }
    }, safe=False)

# --- Chatbot ---
# --- Under Development ---
# OpenAI API configuration
openai.api_key = settings.OPENAI_API_KEY
@require_POST
def chatbot_ai(request):
    try:
        data = json.loads(request.body)
        user_input = data.get('question', '')
        if not user_input:
            return JsonResponse({'error': 'No question provided'}, status=400)
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a book assistant specialized in recommendations and stock management."},
                {"role": "user", "content": user_input}
            ]
        )
        return JsonResponse({'response': response['choices'][0]['message']['content']}, status=200)
    except Exception as e:
        return JsonResponse({'error': f"Chatbot error: {str(e)}"}, status=500)