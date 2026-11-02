from django.shortcuts import render, redirect, get_object_or_404
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .serializers import TourSerializer
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import tour
from .forms import ManageTours
from Signup.views import login_admin

# Create your views here.
def home(request):
    return render(request, 'home.html')

# @login_required(login_url="/login/")
# @user_passes_test(login_admin, login_url="/login/")
# def main_admin_login(request):
#     return render(request, admin.site.urls)

def tours(request):
    tournaments = tour.objects.all()
    return render(request, 'tournaments.html',{'tour':tournaments})

@api_view()
def tour_api(request):
    tournaments = tour.objects.all()
    serializer = TourSerializer(tournaments, many = True)
    return Response({'tour_data':serializer.data})


# def edit_tours(request):
#     return render(request, 'add_edit_tournament.html')

@login_required(login_url="/login/")
@user_passes_test(login_admin, login_url="/login/")
def add_tours(request):
    if request.method == "POST":
        tour_form = ManageTours(request.POST)
        if tour_form.is_valid():
            tour_form.save(commit=False)
            tour_form.user=request.user
            tour_form.save()
            return redirect('tour')
    else:
        tour_form = ManageTours()
    return render(request, 'add_edit_tournament.html', {'form':tour_form})

@login_required(login_url="/login/")
@user_passes_test(login_admin, login_url="/login/")
def edit_tours(request,id):
    registered_tour = get_object_or_404(tour, pk=id)
    if request.method == "POST":
        edit_tour = ManageTours(request.POST, instance=registered_tour)
        if edit_tour.is_valid():
            edit_tour.save(commit=False)
            edit_tour.user=request.user
            edit_tour.save()
            return redirect('tour')
    else:
        edit_tour = ManageTours(instance=registered_tour)
    return render(
        request, 
        'add_edit_tournament.html', 
        {
            'form':edit_tour, 
            'is_edit':True, 
            'reg':registered_tour
        }
    )

@login_required(login_url="/login/")
@user_passes_test(login_admin, login_url="/login/")
def del_tours(request,id):
    registered_tour = get_object_or_404(tour, pk=id)
    if request.method == 'POST':
        registered_tour.delete()
        return redirect('tour')
    return render(request, 'tournaments.html', {'form':registered_tour})
        
