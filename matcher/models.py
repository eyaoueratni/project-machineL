from django.db import models

# Create your models here.
from django.db import models

class Resume(models.Model):
    candidate_name = models.CharField(max_length=100)
    pdf_file = models.FileField(upload_to='resumes/')
    skills = models.TextField(blank=True, null=True)
    education = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.candidate_name

class JobDescription(models.Model):
    position_title = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.position_title

class MatchingResult(models.Model):
    job = models.ForeignKey(JobDescription, on_delete=models.CASCADE)
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE)
    similarity_score = models.FloatField()

    def __str__(self):
        return f"{self.resume} -> {self.job} ({self.similarity_score})"
