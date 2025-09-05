from . import views
from .models import *
from django.shortcuts import render
from django.core.paginator import Paginator
from threading import Thread

THRESHOLD=0.7
def calculate_similarity(genre1: str,genre2: str) -> float:
	s1=set(genre1.split())
	s2=set(genre2.split())
	jaccard_score=len(s1.intersection(s2))/len(s1.union(s2))
	return jaccard_score

def generate_recommendations():
	RecommendedJaccard.objects.all().delete()
	watched=Watched.objects.select_related("movie").all()
	watched_mov_ids=Watched.objects.values_list("movie_id",flat=True)
	unwatched=Movie.objects.exclude(id__in=watched_mov_ids).order_by("id")
	for i in unwatched:
		max_similarity=0
		for j in watched:
			jaccard_score=calculate_similarity(i.genres,j.movie.genres)
			if jaccard_score > max_similarity: max_similarity=jaccard_score
			if jaccard_score > THRESHOLD: break
		if max_similarity>=THRESHOLD:
			RecommendedJaccard.objects.create(
				movie=i,
				score=max_similarity
			)

def movielist(request):
	paginator=Paginator(Movie.objects.all().order_by("id"),10)
	page_no=1
	if request.GET.get("page"): page_no=request.GET.get("page")
	return render(request,"all_movies.html",{"movies":paginator.get_page(page_no)})

def watched(request):
	if request.method=="POST":
		#user marks a movie as 'unwatched', remove from Watched model and generate new recommendations
		movie_obj=Movie.objects.get(id=request.POST.get("movie_id"))
		Watched.objects.get(movie=movie_obj).delete()
	watched=Watched.objects.select_related("movie").all().order_by("id")
	paginator=Paginator(watched,10)
	page_no=1
	if request.GET.get("page"): page_no=request.GET.get("page")
	return render(request,"watched_movies.html",{"movies":paginator.get_page(page_no)})

def unwatched(request):
	if request.method=="POST":
		#user marks a movie as 'watched', add the movie to Watched model and generate new recommendations
		movie_obj=Movie.objects.get(id=request.POST.get("movie_id"))
		Watched.objects.create(
			movie=movie_obj,
			rating=request.POST.get("rating")
		)
		generate_recommendations()		
	watched_mov_ids=Watched.objects.values_list("movie_id",flat=True)
	unwatched=Movie.objects.exclude(id__in=watched_mov_ids).order_by("id")
	paginator=Paginator(unwatched,10)
	page_no=1
	if request.GET.get("page"): page_no=request.GET.get("page")
	return render(request,"unwatched_movies.html",{"movies":paginator.get_page(page_no)})

def movie_info(request):
	try:
		movie=Movie.objects.get(id=request.GET.get("id"))
		return render(request,"movie.html",{"movie":movie})
	except:
		return render(request,"404.html")

def recommended(request):
	if RecommendedJaccard.objects.all().count()==0: 
		return render(request,"recommended.html",{"movies":[]})
	recommended=RecommendedJaccard.objects.select_related("movie").all().order_by("id")
	paginator=Paginator(recommended,10)
	page_no=1
	if request.GET.get("page"): page_no=request.GET.get("page")
	return render(request,"recommended.html",{"movies":paginator.get_page(page_no)})
	
