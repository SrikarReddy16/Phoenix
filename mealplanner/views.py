# views.py
from django.shortcuts import render, redirect, get_object_or_404
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import Student, Ingredient, MealSuggestion
import requests

API_KEY = "CFTvorPjFOPVRAkS4AFfdFqGVGgid9GmdgKrmRh9"
BASE_URL = "https://api.nal.usda.gov/fdc/v1"


# ---------- Home ----------
def home(request):
    return render(request, 'nutrition/home.html')


# ---------- Student Views ----------
def student_list_view(request):
    students = Student.objects.all().order_by('name')
    return render(request, 'nutrition/student_list.html', {'students': students})


def add_student_view(request):
    if request.method == 'POST':
        name = request.POST['name']
        age = request.POST.get('age')
        gender = request.POST.get('gender')
        height = float(request.POST['height'])
        weight = float(request.POST['weight'])
        Student.objects.create(name=name, age=age, gender=gender, height=height, weight=weight)
        return redirect('student_list')
    return render(request, 'nutrition/student_form.html')


# ---------- Ingredient Views ----------
def ingredient_list_view(request):
    ingredients = Ingredient.objects.all()
    return render(request, 'nutrition/ingredients_list.html', {'ingredients': ingredients})


# ---------- Nutrition Helper ----------
def get_food_nutrition(food_name):
    search_url = f"{BASE_URL}/foods/search"
    params = {"query": food_name, "api_key": API_KEY}
    res = requests.get(search_url, params=params).json()

    if not res.get("foods"):
        return None

    fdc_id = res["foods"][0]["fdcId"]
    detail_url = f"{BASE_URL}/food/{fdc_id}"
    details = requests.get(detail_url, params={"api_key": API_KEY}).json()

    nutrients = {}
    for n in details.get("foodNutrients", []):
        # Handle both possible formats safely
        nutrient_info = n.get("nutrient", {})
        name = nutrient_info.get("name", n.get("nutrientName", "")).lower()

        if name in ["energy", "protein", "total lipid (fat)", "carbohydrate, by difference"]:
            key = (
                "fat"
                if name == "total lipid (fat)"
                else ("calories" if name == "energy" else name)
            )
            nutrients[key] = n.get("amount", 0)  # per 100g
    return nutrients


def calculate_grams(target_calories, ingredient_nutrition):
    # Convert per 100g to per gram
    for ing in ingredient_nutrition:
        for k in ingredient_nutrition[ing]:
            ingredient_nutrition[ing][k] = ingredient_nutrition[ing][k] / 100
    
    # Total calories per gram sum
    total_cal_per_g = sum([ingredient_nutrition[i]["calories"] for i in ingredient_nutrition])
    
    # Allocate grams proportionally
    grams = {}
    for i in ingredient_nutrition:
        proportion = ingredient_nutrition[i]["calories"] / total_cal_per_g
        grams[i] = round(proportion * target_calories / ingredient_nutrition[i]["calories"], 1)
    return grams


def get_calorie_target(bmi):
    if bmi < 18.5:
        return 2600, "gain"
    elif bmi < 25:
        return 2100, "maintain"
    elif bmi < 30:
        return 1800, "lose"
    else:
        return 1500, "lose"


# ---------- DRF API View ----------
@api_view(['POST'])
def meal_suggestion_api(request):
    """
    API endpoint that calculates meal suggestion for a given BMI and ingredients list.
    """
    data = request.data
    bmi = data.get("bmi")
    ingredients = data.get("ingredients", [])

    if not bmi or not ingredients:
        return Response({"error": "Please provide BMI and at least one ingredient"}, status=400)
    
    ingredient_nutrition = {}
    missing = []
    for ing in ingredients:
        nutri = get_food_nutrition(ing)
        if nutri:
            ingredient_nutrition[ing] = nutri
        else:
            missing.append(ing)
    
    if not ingredient_nutrition:
        return Response({"error": "Could not fetch nutrition for any ingredient", "missing": missing}, status=404)
    
    daily_calories, goal = get_calorie_target(bmi)
    meal_calories = daily_calories * 0.35  # one meal
    grams = calculate_grams(meal_calories, ingredient_nutrition)
    
    nutrient_summary = {"calories": 0, "protein": 0, "fat": 0, "carbs": 0}
    for ing, g in grams.items():
        nutrient_summary["calories"] += ingredient_nutrition[ing]["calories"] * g
        nutrient_summary["protein"] += ingredient_nutrition[ing].get("protein", 0) * g
        nutrient_summary["fat"] += ingredient_nutrition[ing].get("fat", 0) * g
        nutrient_summary["carbs"] += ingredient_nutrition[ing].get("carbohydrate", 0) * g
    
    nutrient_summary = {k: round(v, 2) for k, v in nutrient_summary.items()}
    
    return Response({
        "bmi": bmi,
        "goal": goal,
        "meal_calories_target": round(meal_calories),
        "ingredients_grams": grams,
        "nutrient_summary": nutrient_summary,
        "missing_ingredients": missing
    })


# ---------- Template View for Meal Suggestion ----------
def meal_suggestion_view(request, student_id):
    student = get_object_or_404(Student, id=student_id)

    ingredients = ["rice", "dal", "vegetables", "egg"]

    ingredient_nutrition = {}
    missing = []

    for ing in ingredients:
        nutri = get_food_nutrition(ing)
        if nutri:
            ingredient_nutrition[ing] = nutri
        else:
            missing.append(ing)

    if not ingredient_nutrition:
        return render(request, 'nutrition/meal_suggestion.html', {
            "student": student,
            "error": "Could not fetch nutrition data. Please check API key or network.",
        })

    daily_calories, goal = get_calorie_target(student.bmi)
    meal_calories = daily_calories * 0.35
    grams = calculate_grams(meal_calories, ingredient_nutrition)

    nutrient_summary = {"calories": 0, "protein": 0, "fat": 0, "carbs": 0}
    for ing, g in grams.items():
        nutrient_summary["calories"] += ingredient_nutrition[ing].get("calories", 0) * g
        nutrient_summary["protein"] += ingredient_nutrition[ing].get("protein", 0) * g
        nutrient_summary["fat"] += ingredient_nutrition[ing].get("fat", 0) * g
        nutrient_summary["carbs"] += ingredient_nutrition[ing].get("carbohydrate", 0) * g

    nutrient_summary = {k: round(v, 2) for k, v in nutrient_summary.items()}

    return render(request, 'nutrition/meal_suggestion.html', {
        "student": student,
        "ingredients_grams": grams,
        "nutrient_summary": nutrient_summary,
        "missing_ingredients": missing,
        "goal": goal,
        "meal_calories_target": round(meal_calories)
    })


# ---------- Teacher Dashboard ----------
def teacher_dashboard_view(request):
    students = Student.objects.all().order_by('-created_at')
    return render(request, 'nutrition/teacher_dashboard.html', {'students': students})
