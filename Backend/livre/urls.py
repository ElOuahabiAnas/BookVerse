from django.urls import path
from .Controller import (
    create_book, get_all_books, get_physical_book_by_id, get_digital_book_by_id,
    get_books_of_user, update_book, update_book_physique, update_book_numerique,
    delete_book, delete_book_numerique, delete_book_physique,
    get_books_by_category, add_book_to_category,
    remove_book_from_category, recommend_books, chatbot_ai, create_digital_book, create_physical_book, get_book_by_id,
    get_physical_books_of_user, get_digital_books_of_user, get_all_categories
)

urlpatterns = [
    # CRUD for books
    path('create/', create_book, name='create_book'),
    path('', get_all_books, name='get_all_books'),

    path('<int:book_id>/', get_book_by_id, name='get_book_by_id'),
    path('update/<int:book_id>/', update_book, name='update_book'),
    path('delete/<int:book_id>/', delete_book, name='delete_book'),

    # Physical books
    path('physical/create/<int:book_id>/', create_physical_book, name='create_physical_book'),
    path('physical/<int:book_id>/', get_physical_book_by_id, name='get_physical_book_by_id'),
    path('my_books/physical/', get_physical_books_of_user, name='get_physical_books_of_user'),
    path('physical/update/<int:book_id>/', update_book_physique, name='update_book_physique'),
    path('physical/delete/<int:book_id>/', delete_book_physique, name='delete_book_physique'),

    # Digital books
    path('digital/create/<int:book_id>/', create_digital_book, name='create_digital_book'),
    path('digital/<int:book_id>/', get_digital_book_by_id, name='get_digital_book_by_id'),
    path('my_books/digital/', get_digital_books_of_user, name='get_digital_books_of_user'),
    path('digital/update/<int:book_id>/', update_book_numerique, name='update_book_numerique'),
    path('digital/delete/<int:book_id>/', delete_book_numerique, name='delete_book_numerique'),

    # User books
    path('my_books/', get_books_of_user, name='get_books_of_user'),

    # Stock management
    # path('<int:book_id>/stock/increment/<str:stock_type>/<int:increment_by>/', increment_stock,
    #      name='increment_stock'),

    # Categories
    path('categories/all/', get_all_categories, name='get_all_categories'),
    path('categories/<int:category_id>/books/', get_books_by_category, name='get_books_by_category'),
    path('categories/<int:category_id>/books/add/<int:book_id>/', add_book_to_category, name='add_book_to_category'),
    path('categories/<int:category_id>/books/remove/<int:book_id>/', remove_book_from_category,
         name='remove_book_from_category'),

    # Recommendations
    path('recommendations/', recommend_books, name='recommend_books'),

    # Chatbot
    path('chatbot/', chatbot_ai, name='chatbot_ai'),
]
