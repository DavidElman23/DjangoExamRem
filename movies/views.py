from django.shortcuts import render, redirect, get_object_or_404
from .models import Movie, Review, Petition, PetitionVote
from django.contrib.auth.decorators import login_required
from django.contrib import messages

# Create your views here.

def index(request):
    search_term = request.GET.get('search')
    if search_term:
        movies = Movie.objects.filter(name__icontains=search_term)
    else:
        movies = Movie.objects.all()
    template_data = {}
    template_data['title'] = 'Movies'
    template_data['movies'] = movies
    return render(request, 'movies/index.html',
                  {'template_data': template_data})

def show(request, id):
    movie = Movie.objects.get(id = id)
    reviews = Review.objects.filter(movie=movie)
    template_data = {}
    template_data['title'] = movie.name
    template_data['movie'] = movie
    template_data['reviews'] = reviews
    return render(request, 'movies/show.html', {'template_data' : template_data})

@login_required
def create_review(request, id):
    if request.method == 'POST' and request.POST['comment'] != '':
        movie = Movie.objects.get(id=id)
        review = Review()
        review.comment = request.POST['comment']
        review.movie = movie
        review.user = request.user
        review.save()
        return redirect('movies.show', id=id)
    else:
        return redirect('movies.show', id=id)


@login_required
def edit_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id)
    if request.user != review.user:
        return redirect('movies.show', id=id)
    if request.method == 'GET':
        template_data = {}
        template_data['title'] = 'Edit Review'
        template_data['review'] = review
        return render(request, 'movies/edit_review.html',
            {'template_data': template_data})
    elif request.method == 'POST' and request.POST['comment'] != '':
        review = Review.objects.get(id=review_id)
        review.comment = request.POST['comment']
        review.save()
        return redirect('movies.show', id=id)
    else:
        return redirect('movies.show', id=id)

@login_required
def delete_review(request, id, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    review.delete()
    return redirect('movies.show', id=id)



def petitions(request):
    all_petitions = Petition.objects.all().order_by('-created_at')

    if request.user.is_authenticated:
        user_votes = PetitionVote.objects.filter(user=request.user).values_list('petition_id', flat=True)
        for petition in all_petitions:
            petition.has_voted = petition.id in user_votes
    else:
        for petition in all_petitions:
            petition.has_voted = False

    template_data = {
        'title': 'Petitions',
        'petitions': all_petitions
    }
    return render(request, 'movies/petitions.html', {'template_data': template_data})

@login_required
def create_petition(request):
    if request.method == 'POST':
        movie_name = request.POST.get('movie_name')
        description = request.POST.get('description', '')

        if movie_name:
            Petition.objects.create(
                movie_name=movie_name,
                description=description,
                user=request.user
            )
            messages.success(request, "Petition created successfully.")
        else:
            messages.error(request, "Movie name is required.")

    return redirect('movies.petitions')

@login_required
def vote_petition(request, petition_id):
    petition = get_object_or_404(Petition, id=petition_id)
    already_voted = PetitionVote.objects.filter(petition=petition, user=request.user).exists()

    if not already_voted:
        PetitionVote.objects.create(petition=petition, user=request.user)
        messages.success(request, f"You voted for {petition.movie_name}.")
    else:
        messages.warning(request, "You have already voted for this petition.")

    return redirect('movies.petitions')