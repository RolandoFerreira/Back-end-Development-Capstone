from django.contrib.auth import login, logout
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse
from django.contrib.auth.hashers import make_password

from concert.forms import LoginForm, SignUpForm
from concert.models import Concert, ConcertAttending
import requests as req


def index(request):
    return render(request, "index.html")


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            # Check if user already exists
            if User.objects.filter(username=username).exists():
                return render(request, "signup.html", {
                    "form": form,
                    "error": "User already exists"
                })
            user = User.objects.create(
                username=username,
                password=make_password(password)
            )
            login(request, user)
            return HttpResponseRedirect(reverse("index"))
    else:
        form = SignUpForm()
    return render(request, "signup.html", {"form": form})


def login_view(request):
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data["username"]
            password = form.cleaned_data["password"]
            try:
                user = User.objects.get(username=username)
                if user.check_password(password):
                    login(request, user)
                    return HttpResponseRedirect(reverse("index"))
                else:
                    return render(request, "login.html", {
                        "form": form,
                        "error": "Invalid username or password"
                    })
            except User.DoesNotExist:
                return render(request, "login.html", {
                    "form": form,
                    "error": "Invalid username or password"
                })
    else:
        form = LoginForm()
    return render(request, "login.html", {"form": form})


def logout_view(request):
    logout(request)
    return HttpResponseRedirect(reverse("login"))


def songs(request):
    songs = {"songs": []}
    try:
        songs_url = "http://localhost:5001/song"
        response = req.get(songs_url)
        songs = response.json()
    except Exception as e:
        print(f"Error fetching songs: {e}")
        # Fallback dummy data if microservice is not running
        songs = {"songs": [{"id": 1, "title": "duis faucibus accumsan odio curabitur convallis", "lyrics": "Morbi non lectus. Aliquam sit amet diam in magna bibendum imperdiet. Nullam orci pede, venenatis non, sodales sed, tincidunt eu, felis."}]}
    return render(request, "songs.html", {"songs": songs["songs"]})


def photos(request):
    photos = []
    try:
        photos_url = "http://localhost:5002/picture"
        response = req.get(photos_url)
        photos = response.json()
    except Exception as e:
        print(f"Error fetching photos: {e}")
        # Fallback dummy data if microservice is not running
        photos = [{
            "id": 1,
            "pic_url": "http://dummyimage.com/136x100.png/5fa2dd/ffffff",
            "event_country": "United States",
            "event_state": "District of Columbia",
            "event_city": "Washington",
            "event_date": "11/16/2022"
        }]
    return render(request, "photos.html", {"photos": photos})


def concerts(request):
    if request.user.is_authenticated:
        lst_of_concert = []
        concert_objects = Concert.objects.all()
        for item in concert_objects:
            try:
                status = item.attendee.filter(
                    user=request.user).first().attending
            except:
                status = "-"
            lst_of_concert.append({
                "concert": item,
                "status": status
            })
        return render(request, "concerts.html", {"concerts": lst_of_concert})
    else:
        return HttpResponseRedirect(reverse("login"))


def concert_detail(request, id):
    if request.user.is_authenticated:
        obj = Concert.objects.get(pk=id)
        try:
            status = obj.attendee.filter(
                user=request.user).first().attending
        except:
            status = "-"
        return render(request, "concert_detail.html", {
            "concert_details": obj,
            "status": status,
            "attending_choices": ConcertAttending.AttendingChoices.choices
        })
    else:
        return HttpResponseRedirect(reverse("login"))


def concert_attendee(request):
    if request.user.is_authenticated:
        if request.method == "POST":
            concert_id = request.POST.get("concert_id")
            attendee_status = request.POST.get("attendee_choice")
            concert_attendee_object = ConcertAttending.objects.filter(
                concert_id=concert_id,
                user=request.user
            ).first()
            if concert_attendee_object:
                concert_attendee_object.attending = attendee_status
                concert_attendee_object.save()
            else:
                ConcertAttending.objects.create(
                    concert_id=concert_id,
                    user=request.user,
                    attending=attendee_status
                )
        return HttpResponseRedirect(reverse("concerts"))
    else:
        return HttpResponseRedirect(reverse("index"))