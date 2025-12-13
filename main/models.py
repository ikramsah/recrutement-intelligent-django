from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator

class Competence(models.Model):
    """Compétences techniques ou soft skills"""
    nom = models.CharField(max_length=100, unique=True)
    categorie = models.CharField(max_length=50, choices=[
        ('technique', 'Technique'),
        ('soft_skill', 'Soft Skill'),
        ('langue', 'Langue'),
    ])
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name_plural = "Compétences"


class Candidat(models.Model):
    """Profil candidat"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    telephone = models.CharField(max_length=20)
    ville = models.CharField(max_length=100)
    
    # Parcours
    annees_experience = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    niveau_etude = models.CharField(max_length=50, choices=[
        ('bac', 'Bac'),
        ('bac+2', 'Bac+2'),
        ('bac+3', 'Bac+3/Licence'),
        ('bac+5', 'Bac+5/Master'),
        ('doctorat', 'Doctorat'),
    ])
    
    # Fichiers
    cv = models.FileField(upload_to='cvs/', blank=True, null=True)
    photo = models.ImageField(upload_to='photos/', blank=True, null=True)
    
    # Compétences
    competences = models.ManyToManyField(Competence, related_name='candidats')
    
    # Préférences
    salaire_min = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True
    )
    types_contrat = models.CharField(max_length=100, choices=[
        ('cdi', 'CDI'),
        ('cdd', 'CDD'),
        ('stage', 'Stage'),
        ('freelance', 'Freelance'),
    ])
    
    disponibilite = models.DateField(blank=True, null=True)
    bio = models.TextField(blank=True)
    
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.ville}"
    
    class Meta:
        verbose_name_plural = "Candidats"


class Offre(models.Model):
    """Offre d'emploi"""
    recruteur = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='offres'
    )
    
    titre = models.CharField(max_length=200)
    entreprise = models.CharField(max_length=200)
    ville = models.CharField(max_length=100)
    
    description = models.TextField()
    missions = models.TextField()
    profil_recherche = models.TextField()
    
    # Critères
    type_contrat = models.CharField(max_length=50, choices=[
        ('cdi', 'CDI'),
        ('cdd', 'CDD'),
        ('stage', 'Stage'),
        ('freelance', 'Freelance'),
    ])
    
    annees_experience_min = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)]
    )
    annees_experience_max = models.IntegerField(
        blank=True, 
        null=True,
        validators=[MinValueValidator(0)]
    )
    
    niveau_etude_min = models.CharField(max_length=50, choices=[
        ('bac', 'Bac'),
        ('bac+2', 'Bac+2'),
        ('bac+3', 'Bac+3/Licence'),
        ('bac+5', 'Bac+5/Master'),
        ('doctorat', 'Doctorat'),
    ])
    
    salaire_min = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        blank=True,
        null=True
    )
    salaire_max = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        blank=True,
        null=True
    )
    
    # Compétences requises
    competences_requises = models.ManyToManyField(
        Competence, 
        related_name='offres'
    )
    
    # Statut
    active = models.BooleanField(default=True)
    date_limite = models.DateField(blank=True, null=True)
    
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.titre} - {self.entreprise}"
    
    class Meta:
        verbose_name_plural = "Offres"
        ordering = ['-date_creation']


class Candidature(models.Model):
    """Candidature d'un candidat à une offre"""
    candidat = models.ForeignKey(
        Candidat, 
        on_delete=models.CASCADE,
        related_name='candidatures'
    )
    offre = models.ForeignKey(
        Offre, 
        on_delete=models.CASCADE,
        related_name='candidatures'
    )
    
    # Matching
    score_match = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text="Score de compatibilité en %"
    )
    
    # Statut
    statut = models.CharField(max_length=50, choices=[
        ('en_attente', 'En attente'),
        ('vue', 'Vue'),
        ('retenue', 'Retenue'),
        ('entretien', 'Entretien'),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
    ], default='en_attente')
    
    lettre_motivation = models.TextField(blank=True)
    
    date_candidature = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    notes_recruteur = models.TextField(blank=True)
    
    def __str__(self):
        return f"{self.candidat.user.get_full_name()} -> {self.offre.titre}"
    
    class Meta:
        verbose_name_plural = "Candidatures"
        ordering = ['-score_match', '-date_candidature']
        unique_together = ['candidat', 'offre']  # Un candidat ne peut postuler qu'une fois par offre

class Job(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField()
    
 
class Application(models.Model):
    job = models.ForeignKey('Job', on_delete=models.CASCADE)
    candidate_name = models.CharField(max_length=100)
    candidate_email = models.EmailField()
    resume = models.FileField(upload_to='resumes/')
    # ajoute d'autres champs si nécessaire
   # autres champs...        