from django.urls import path
from . import views

# Removed app_name so that global URL names work as they did in MVP

urlpatterns = [
    path('', views.home, name='home'),
    path('documents/', views.documents_list, name='documents_list'),
    path('documents/<int:pk>/', views.document_detail, name='document_detail'),
    path('generate/', views.generate_page, name='generate_page'),
    path('docs/', views.docs, name='docs'),
    
    # APIs
    path('api/generate/', views.generate_document, name='api_generate_document'),
    path('api/export/<int:pk>/', views.export_document, name='export_document'),
]
