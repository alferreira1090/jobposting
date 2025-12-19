from django.urls import path
from . import views

app_name = 'jobposting'

urlpatterns = [
    path('candidates/register/', views.CandidateRegistrationView.as_view(), name='candidate_register'),
    # Dashboard URLs
    path('dashboard/candidate/', views.candidate_dashboard_placeholder, name='candidate_dashboard'),
    path('dashboard/manager/', views.manager_dashboard, name='manager_dashboard'),
    
    # Position management URLs (managers)
    path('positions/', views.PositionListView.as_view(), name='position_list'),
    path('positions/create/', views.PositionCreateView.as_view(), name='position_create'),
    path('positions/<int:pk>/edit/', views.PositionUpdateView.as_view(), name='position_update'),
    path('positions/<int:pk>/close/', views.position_close, name='position_close'),
    path('positions/<int:pk>/reopen/', views.position_reopen, name='position_reopen'),
    
    # Position browsing URLs (candidates)
    path('positions/browse/', views.PositionBrowseView.as_view(), name='position_browse'),
    
    # Application URLs (candidates)
    path('positions/<int:position_pk>/apply/', views.ApplicationCreateView.as_view(), name='application_create'),
    path('applications/', views.CandidateApplicationListView.as_view(), name='candidate_applications'),
    path('applications/<int:pk>/withdraw/', views.application_withdraw, name='application_withdraw'),
    
    # Manager application management URLs
    path('manager/applications/', views.ManagerApplicationListView.as_view(), name='manager_applications'),
    path('manager/applications/<int:pk>/', views.ApplicationDetailView.as_view(), name='application_detail'),
    path('positions/<int:position_pk>/applications/', views.PositionApplicationsView.as_view(), name='position_applications'),
]