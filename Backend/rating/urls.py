from django.urls import path, include
from .Controller import *
urlpatterns = [
path('<int:rating_id>', get_rating, name='ratingBYID'),
    path('Update/<int:rating_id>', UpdateRating, name='UpdateratingBYID'),
path('Delete/<int:rating_id>', DeleteRating, name='DeleteratingBYID'),
path('Livre/<int:livre_id>', BookRatings, name='BOOKRATINGS'),
# path('LivreR/<int:livre_id>', BookRating, name='BOOKRATINGS'),

]