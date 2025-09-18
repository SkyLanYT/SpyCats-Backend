from django.db import models
from django.core.validators import MinValueValidator

class SpyCat(models.Model):
    name = models.CharField(max_length=100)
    years_of_experience = models.PositiveIntegerField(default=0)
    breed = models.CharField(max_length=100)
    salary = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)])

    def __str__(self):
        return f"{self.name} ({self.breed})"

class Mission(models.Model):
    is_completed = models.BooleanField(default=False)
    assigned_cat = models.OneToOneField(
        SpyCat, null=True, blank=True, on_delete=models.SET_NULL, related_name="assigned_mission"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Mission #{self.id}"

class Target(models.Model):
    mission = models.ForeignKey(Mission, on_delete=models.CASCADE, related_name="targets")
    name = models.CharField(max_length=120)
    country = models.CharField(max_length=80)
    notes = models.TextField(blank=True, default="")
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} ({self.country})"
