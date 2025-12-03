from django.urls import path
from . import views

urlpatterns = [
    # Page d'accueil
    path('', views.home, name='home'),
    
    # Offres
    path('offres/', views.liste_offres, name='liste_offres'),
    path('offres/<int:offre_id>/', views.detail_offre, name='detail_offre'),
    
    # Candidature
    path('offres/<int:offre_id>/postuler/', views.postuler, name='postuler'),
    path('mes-candidatures/', views.mes_candidatures, name='mes_candidatures'),
    
    # Dashboard Candidat
    path('dashboard/candidat/', views.dashboard_candidat, name='dashboard_candidat'),
    
    # Dashboard Recruteur
    path('dashboard/recruteur/', views.dashboard_recruteur, name='dashboard_recruteur'),
    path('offres/<int:offre_id>/candidatures/', views.candidatures_offre, name='candidatures_offre'),
]