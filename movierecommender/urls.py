from . import views
from django.urls import path, include


urlpatterns = [
	path(route="",view=views.movielist,name="all movies (homepage)"),
    path(route="list",view=views.movielist,name="all movies"),
    path(route="watched",view=views.watched,name="watched movies"),
    path(route="unwatched",view=views.unwatched,name="unwatched movies"),
    path(route="recommended",view=views.recommended,name="recommended movies"),
    path(route="movie",view=views.movie_info,name="movie information"),    
]
