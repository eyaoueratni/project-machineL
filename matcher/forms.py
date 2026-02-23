from django import forms
from .models import Resume, JobDescription

class ResumeForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ['candidate_name', 'pdf_file']

class JobDescriptionForm(forms.ModelForm):
    class Meta:
        model = JobDescription
        fields = ['position_title', 'description']
