import json
from urllib.parse import quote_plus
from urllib.request import urlopen

from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Habit


def landing_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    return render(request, "tracker/landing.html")


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard")

    form = UserCreationForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect("dashboard")

    return render(request, "registration/signup.html", {"form": form})


@login_required
def dashboard_view(request):
    habits = Habit.objects.filter(user=request.user)
    for habit in habits:
        habit.check_for_broken_streak()
    return render(request, "tracker/dashboard.html", {"habits": habits})


@login_required
def add_habit(request):
    error = None
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if not name:
            error = "Please enter a habit name."
        elif len(name) > 150:
            error = "Habit names must be 150 characters or fewer."
        else:
            Habit.objects.create(user=request.user, name=name)
            return redirect("dashboard")
    return render(request, "tracker/add_habit.html", {"error": error})


def _nutrition_from_open_food_facts(food_name):
    """Return the first Open Food Facts match and values measured per 100 g."""
    url = (
        "https://world.openfoodfacts.org/cgi/search.pl?"
        f"search_terms={quote_plus(food_name)}&search_simple=1&action=process&json=1&page_size=1"
    )
    try:
        with urlopen(url, timeout=5) as response:
            payload = json.load(response)
    except (OSError, ValueError, json.JSONDecodeError):
        return None

    products = payload.get("products", [])
    if not products:
        return None

    product = products[0]
    nutrients = product.get("nutriments", {})
    calories = nutrients.get("energy-kcal_100g", nutrients.get("energy-kcal_value"))
    if calories is None:
        return None

    def number(key):
        value = nutrients.get(key, 0)
        return round(float(value or 0), 1)

    return {
        "name": product.get("product_name") or food_name.title(),
        "calories": number("energy-kcal_100g") if nutrients.get("energy-kcal_100g") is not None else round(float(calories), 1),
        "protein": number("proteins_100g"),
        "fat": number("fat_100g"),
        "sugar": number("sugars_100g"),
    }


@login_required
def nutrition_lookup(request):
    query = request.GET.get("food", "").strip()
    nutrition = _nutrition_from_open_food_facts(query) if query else None
    no_result = bool(query and not nutrition)
    return render(request, "tracker/nutrition.html", {
        "query": query,
        "nutrition": nutrition,
        "no_result": no_result,
    })


@login_required
def edit_habit(request, habit_id):
    habit = get_object_or_404(Habit, id=habit_id, user=request.user)
    error = None

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        if not name:
            error = "Please enter a habit name."
        elif len(name) > 150:
            error = "Habit names must be 150 characters or fewer."
        else:
            habit.name = name
            habit.save(update_fields=["name"])
            return redirect("dashboard")

    return render(request, "tracker/edit_habit.html", {"habit": habit, "error": error})


@login_required
@require_POST
def delete_habit(request, habit_id):
    habit = get_object_or_404(Habit, id=habit_id, user=request.user)
    habit.delete()
    return redirect("dashboard")


@login_required
@require_POST
def mark_habit_done(request, habit_id):
    habit = get_object_or_404(Habit, id=habit_id, user=request.user)
    return JsonResponse({"success": True, "new_streak": habit.complete_today()})
