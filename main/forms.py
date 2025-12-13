from django import forms
from .models import Job, Application
from .models import Candidat
 
class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description']

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = []

  
class CandidatForm(forms.ModelForm):
    class Meta:
        model = Candidat
        fields = [
            'telephone',
            'ville',
            'annees_experience',
            'niveau_etude',
            'types_contrat',
            'competences',
            'cv',
        ]
        widgets = {
            'competences': forms.CheckboxSelectMultiple(),
        }

