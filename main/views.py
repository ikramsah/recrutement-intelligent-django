from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Offre, Candidat, Candidature, Competence

from .forms import CandidatForm

def home(request):
    """Page d'accueil"""
    offres_recentes = Offre.objects.filter(active=True).order_by('-date_creation')[:6]
    context = {
        'offres': offres_recentes
    }
    return render(request, 'main/home.html', context)


def liste_offres(request):
    """Liste toutes les offres actives"""
    offres = Offre.objects.filter(active=True)
    
    # Filtres de recherche
    search = request.GET.get('search', '')
    ville = request.GET.get('ville', '')
    type_contrat = request.GET.get('type_contrat', '')
    
    if search:
        offres = offres.filter(
            Q(titre__icontains=search) | 
            Q(entreprise__icontains=search) |
            Q(description__icontains=search)
        )
    
    if ville:
        offres = offres.filter(ville__icontains=ville)
    
    if type_contrat:
        offres = offres.filter(type_contrat=type_contrat)
    
    context = {
        'offres': offres,
        'search': search,
        'ville': ville,
        'type_contrat': type_contrat,
    }
    return render(request, 'main/liste_offres.html', context)


def detail_offre(request, offre_id):
    """Détail d'une offre"""
    offre = get_object_or_404(Offre, id=offre_id, active=True)
    
    # Si l'utilisateur est connecté et a un profil candidat
    candidature_existante = None
    score_match = 0
    
    if request.user.is_authenticated:
        try:
            candidat = request.user.candidat
            # Vérifier si déjà postulé
            candidature_existante = Candidature.objects.filter(
                candidat=candidat, 
                offre=offre
            ).first()
            
            # Calculer le score de match
            score_match = calculer_score_match(candidat, offre)
            
        except Candidat.DoesNotExist:
            pass
    
    context = {
        'offre': offre,
        'candidature_existante': candidature_existante,
        'score_match': score_match,
    }
    return render(request, 'main/detail_offre.html', context)


@login_required
def postuler(request, offre_id):
    """Postuler à une offre"""
    offre = get_object_or_404(Offre, id=offre_id, active=True)
    
    try:
        candidat = request.user.candidat
    except Candidat.DoesNotExist:
        messages.error(request, "Vous devez créer un profil candidat avant de postuler.")
        return redirect('creer_profil')
    
    # Vérifier si déjà postulé
    if Candidature.objects.filter(candidat=candidat, offre=offre).exists():
        messages.warning(request, "Vous avez déjà postulé à cette offre.")
        return redirect('detail_offre', offre_id=offre_id)
    
    if request.method == 'POST':
        lettre_motivation = request.POST.get('lettre_motivation', '')
        
        # Calculer le score de match
        score = calculer_score_match(candidat, offre)
        
        # Créer la candidature
        candidature = Candidature.objects.create(
            candidat=candidat,
            offre=offre,
            lettre_motivation=lettre_motivation,
            score_match=score
        )
        
        messages.success(request, f"Candidature envoyée avec succès ! Score de compatibilité : {score}%")
        return redirect('mes_candidatures')
    
    return render(request, 'main/postuler.html', {'offre': offre})


@login_required
def dashboard_candidat(request):
    """Dashboard du candidat avec recommandations"""
    try:
        candidat = request.user.candidat
    except Candidat.DoesNotExist:
        messages.warning(request, "Créez votre profil pour voir les recommandations.")
        return redirect('creer_profil')
    
    # Offres recommandées (calculer score pour chaque offre)
    offres_actives = Offre.objects.filter(active=True)
    offres_avec_score = []
    
    for offre in offres_actives:
        score = calculer_score_match(candidat, offre)
        offres_avec_score.append({
            'offre': offre,
            'score': score
        })
    
    # Trier par score décroissant
    offres_avec_score.sort(key=lambda x: x['score'], reverse=True)
    
    # Prendre les 10 meilleures
    top_offres = offres_avec_score[:10]
    
    context = {
        'candidat': candidat,
        'offres_recommandees': top_offres
    }
    return render(request, 'main/dashboard_candidat.html', context)


@login_required
def mes_candidatures(request):
    """Liste des candidatures du candidat"""
    try:
        candidat = request.user.candidat
        candidatures = Candidature.objects.filter(candidat=candidat).order_by('-date_candidature')
    except Candidat.DoesNotExist:
        messages.warning(request, "Créez votre profil candidat.")
        return redirect('creer_profil')
    
    context = {
        'candidatures': candidatures
    }
    return render(request, 'main/mes_candidatures.html', context)


@login_required
def dashboard_recruteur(request):
    """Dashboard du recruteur"""
    mes_offres = Offre.objects.filter(recruteur=request.user)
    
    # Statistiques
    total_offres = mes_offres.count()
    total_candidatures = Candidature.objects.filter(offre__in=mes_offres).count()
    
    context = {
        'mes_offres': mes_offres,
        'total_offres': total_offres,
        'total_candidatures': total_candidatures,
    }
    return render(request, 'main/dashboard_recruteur.html', context)


@login_required
def candidatures_offre(request, offre_id):
    """Liste des candidatures pour une offre (vue recruteur)"""
    offre = get_object_or_404(Offre, id=offre_id, recruteur=request.user)
    candidatures = Candidature.objects.filter(offre=offre).order_by('-score_match')
    
    context = {
        'offre': offre,
        'candidatures': candidatures
    }
    return render(request, 'main/candidatures_offre.html', context)


# ==================== FONCTION DE MATCHING ====================

def calculer_score_match(candidat, offre):
    """
    Calcule le score de compatibilité entre un candidat et une offre
    Retourne un score entre 0 et 100
    """
    score = 0
    
    # 1. Compétences (50 points max)
    competences_candidat = set(candidat.competences.all())
    competences_requises = set(offre.competences_requises.all())
    
    if competences_requises:
        competences_communes = competences_candidat & competences_requises
        score_competences = (len(competences_communes) / len(competences_requises)) * 50
        score += score_competences
    else:
        score += 25  # Si pas de compétences requises, score neutre
    
    # 2. Expérience (25 points max)
    exp_candidat = candidat.annees_experience
    exp_min = offre.annees_experience_min
    exp_max = offre.annees_experience_max or 100
    
    if exp_min <= exp_candidat <= exp_max:
        score += 25  # Expérience parfaite
    elif exp_candidat >= exp_min:
        score += 15  # Surqualifié
    else:
        # Pénalité si sous-qualifié
        ratio = exp_candidat / exp_min if exp_min > 0 else 0
        score += ratio * 15
    
    # 3. Niveau d'études (15 points max)
    niveaux = ['bac', 'bac+2', 'bac+3', 'bac+5', 'doctorat']
    try:
        niveau_candidat_index = niveaux.index(candidat.niveau_etude)
        niveau_offre_index = niveaux.index(offre.niveau_etude_min)
        
        if niveau_candidat_index >= niveau_offre_index:
            score += 15
        else:
            score += (niveau_candidat_index / niveau_offre_index) * 10
    except ValueError:
        score += 7  # Score neutre si erreur
    
    # 4. Localisation (10 points max)
    if candidat.ville.lower() == offre.ville.lower():
        score += 10
    else:
        score += 5  # Bonus partiel si différent (mobilité possible)
    
    return round(min(score, 100))  # Max 100 points

@login_required
def creer_profil(request):
    if hasattr(request.user, 'candidat'):
        return redirect('mes_candidatures')

    if request.method == 'POST':
        form = CandidatForm(request.POST, request.FILES)
        if form.is_valid():
            candidat = form.save(commit=False)
            candidat.user = request.user
            candidat.save()
            form.save_m2m()  # pour les ManyToMany comme competences
            return redirect('mes_candidatures')
    else:
        form = CandidatForm()

    return render(request, 'main/creer_profil.html', {'form': form})
