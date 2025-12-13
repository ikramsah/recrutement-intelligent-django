from . import views
from django.urls import path

urlpatterns = [
    # Pages principales
    path('', views.home, name='home'),
    path('offres/', views.liste_offres, name='liste_offres'),
    path('offres/<int:offre_id>/', views.detail_offre, name='detail_offre'),
    path('offres/<int:offre_id>/postuler/', views.postuler, name='postuler'),
    
    # Candidat
    path('mes-candidatures/', views.mes_candidatures, name='mes_candidatures'),
    path('dashboard/candidat/', views.dashboard_candidat, name='dashboard_candidat'),
    path('creer-profil/', views.creer_profil, name='creer_profil'),  # ← ajouté

    # Recruteur
    path('dashboard/recruteur/', views.dashboard_recruteur, name='dashboard_recruteur'),
    path('offres/<int:offre_id>/candidatures/', views.candidatures_offre, name='candidatures_offre'),
]
