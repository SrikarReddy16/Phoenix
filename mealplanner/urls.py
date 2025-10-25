from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('students/', views.student_list_view, name='student_list'),
    path('students/add/', views.add_student_view, name='add_student'),
    path('ingredients/', views.ingredient_list_view, name='ingredient_list'),
    path('teacher/dashboard/', views.teacher_dashboard_view, name='teacher_dashboard'),
    path('meal-suggestion/<int:student_id>/', views.meal_suggestion_view, name='meal_suggestion'),
]
