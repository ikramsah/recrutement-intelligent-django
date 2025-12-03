from django.contrib import admin
from .models import Competence, Candidat, Offre, Candidature


@admin.register(Competence)
class CompetenceAdmin(admin.ModelAdmin):
    list_display = ['nom', 'categorie']
    list_filter = ['categorie']
    search_fields = ['nom']
    ordering = ['nom']


@admin.register(Candidat)
class CandidatAdmin(admin.ModelAdmin):
    list_display = ['user', 'ville', 'annees_experience', 'niveau_etude', 'date_creation']
    list_filter = ['niveau_etude', 'types_contrat', 'ville']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'ville']
    filter_horizontal = ['competences']  # Interface pratique pour les ManyToMany
    readonly_fields = ['date_creation', 'date_modification']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user', 'telephone', 'ville')
        }),
        ('Parcours', {
            'fields': ('annees_experience', 'niveau_etude', 'bio')
        }),
        ('Fichiers', {
            'fields': ('cv', 'photo')
        }),
        ('Compétences', {
            'fields': ('competences',)
        }),
        ('Préférences', {
            'fields': ('salaire_min', 'types_contrat', 'disponibilite')
        }),
        ('Dates', {
            'fields': ('date_creation', 'date_modification'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ['titre', 'entreprise', 'ville', 'type_contrat', 'active', 'date_creation']
    list_filter = ['active', 'type_contrat', 'ville', 'niveau_etude_min']
    search_fields = ['titre', 'entreprise', 'description']
    filter_horizontal = ['competences_requises']
    readonly_fields = ['date_creation', 'date_modification']
    date_hierarchy = 'date_creation'
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('recruteur', 'titre', 'entreprise', 'ville')
        }),
        ('Description', {
            'fields': ('description', 'missions', 'profil_recherche')
        }),
        ('Critères', {
            'fields': (
                'type_contrat', 
                'annees_experience_min', 
                'annees_experience_max',
                'niveau_etude_min',
                'salaire_min',
                'salaire_max'
            )
        }),
        ('Compétences', {
            'fields': ('competences_requises',)
        }),
        ('Statut', {
            'fields': ('active', 'date_limite')
        }),
        ('Dates', {
            'fields': ('date_creation', 'date_modification'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activer_offres', 'desactiver_offres']
    
    def activer_offres(self, request, queryset):
        updated = queryset.update(active=True)
        self.message_user(request, f"{updated} offre(s) activée(s).")
    activer_offres.short_description = "Activer les offres sélectionnées"
    
    def desactiver_offres(self, request, queryset):
        updated = queryset.update(active=False)
        self.message_user(request, f"{updated} offre(s) désactivée(s).")
    desactiver_offres.short_description = "Désactiver les offres sélectionnées"


@admin.register(Candidature)
class CandidatureAdmin(admin.ModelAdmin):
    list_display = [
        'candidat', 
        'offre', 
        'score_match', 
        'statut', 
        'date_candidature'
    ]
    list_filter = ['statut', 'date_candidature']
    search_fields = [
        'candidat__user__first_name', 
        'candidat__user__last_name',
        'offre__titre',
        'offre__entreprise'
    ]
    readonly_fields = ['date_candidature', 'date_modification', 'score_match']
    date_hierarchy = 'date_candidature'
    
    fieldsets = (
        ('Candidature', {
            'fields': ('candidat', 'offre', 'score_match')
        }),
        ('Statut et suivi', {
            'fields': ('statut', 'notes_recruteur')
        }),
        ('Lettre de motivation', {
            'fields': ('lettre_motivation',),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('date_candidature', 'date_modification'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['marquer_vue', 'marquer_retenue', 'marquer_entretien']
    
    def marquer_vue(self, request, queryset):
        updated = queryset.update(statut='vue')
        self.message_user(request, f"{updated} candidature(s) marquée(s) comme vue(s).")
    marquer_vue.short_description = "Marquer comme vue"
    
    def marquer_retenue(self, request, queryset):
        updated = queryset.update(statut='retenue')
        self.message_user(request, f"{updated} candidature(s) retenue(s).")
    marquer_retenue.short_description = "Marquer comme retenue"
    
    def marquer_entretien(self, request, queryset):
        updated = queryset.update(statut='entretien')
        self.message_user(request, f"{updated} candidature(s) en entretien.")
    marquer_entretien.short_description = "Marquer en entretien"
    