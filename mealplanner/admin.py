from django.contrib import admin
from .models import Student, Ingredient, MealSuggestion, Teacher, MealSchedule

admin.site.register(Student)
admin.site.register(Ingredient)
admin.site.register(MealSuggestion)
admin.site.register(Teacher)
admin.site.register(MealSchedule)
