from djongo import models

class StudentProfile(models.Model):
    education = models.CharField(max_length=100)
    skills = models.JSONField()  # Store skills as a list of strings
    location = models.CharField(max_length=100)
    preferences = models.JSONField() # Store preferences as a dictionary or list

    def __str__(self):
        return f"Student Profile ({self.id})"

class Internship(models.Model):
    title = models.CharField(max_length=255)
    company = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    category = models.CharField(max_length=255)
    education_level_required = models.CharField(max_length=255)
    skills_required = models.JSONField()
    stipend_per_month = models.IntegerField()
    duration_months = models.IntegerField()
    start_date = models.DateField()
    end_date = models.DateField()
    description = models.TextField()
    posted_date = models.DateField()

    def __str__(self):
        return self.title
