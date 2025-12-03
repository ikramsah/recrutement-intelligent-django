from django import forms
from .models import Job, Application

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'location', 'is_active']

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = []
