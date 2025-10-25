from django.db import models
from django.utils import timezone

class Student(models.Model):
    GENDER_CHOICES = [('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')]

    name = models.CharField(max_length=100)
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    height = models.FloatField(help_text="Height in meters (e.g., 1.70)")
    weight = models.FloatField(help_text="Weight in kilograms (e.g., 65.5)")
    bmi = models.FloatField(null=True, blank=True)
    bmi_status = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def save(self, *args, **kwargs):
        if self.height > 0:
            self.bmi = round(self.weight / (self.height ** 2), 2)
            self.bmi_status = self.get_bmi_status()
        super().save(*args, **kwargs)

    def get_bmi_status(self):
        if self.bmi < 18.5:
            return "Underweight"
        elif 18.5 <= self.bmi < 24.9:
            return "Normal"
        elif 25 <= self.bmi < 29.9:
            return "Overweight"
        else:
            return "Obese"

    def __str__(self):
        return f"{self.name} ({self.bmi_status})"

class Ingredient(models.Model):
    name = models.CharField(max_length=100, unique=True)
    calories = models.FloatField()
    protein = models.FloatField()
    fat = models.FloatField()
    carbohydrates = models.FloatField()

    def __str__(self):
        return self.name

class MealSuggestion(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='meal_suggestions')
    created_at = models.DateTimeField(default=timezone.now)
    total_calories = models.FloatField()
    goal = models.CharField(max_length=20, choices=[('gain', 'Gain Weight'), ('maintain', 'Maintain Weight'), ('lose', 'Lose Weight')])

    def __str__(self):
        return f"Meal for {self.student.name} ({self.goal})"

class Teacher(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    assigned_students = models.ManyToManyField(Student, blank=True, related_name='teachers')

    def __str__(self):
        return self.name

class MealSchedule(models.Model):
    DAYS = [('Mon', 'Monday'), ('Tue', 'Tuesday'), ('Wed', 'Wednesday'), ('Thu', 'Thursday'), ('Fri', 'Friday'), ('Sat', 'Saturday'), ('Sun', 'Sunday')]
    day = models.CharField(max_length=3, choices=DAYS, unique=True)
    recipes = models.TextField()

    def __str__(self):
        return f"{self.get_day_display()} - {self.recipes}"
