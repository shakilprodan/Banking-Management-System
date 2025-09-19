from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('deposit/', views.deposit, name='deposit'),
    path('withdraw/', views.withdraw, name='withdraw'),
    path('transactions/', views.transaction_report, name='transaction_report'),
    path('settings/', views.account_settings, name='account_settings'),
    
    # Admin URLs
    path('admin-panel/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/account-types/', views.manage_account_types, name='manage_account_types'),
    path('admin/apply-interest/', views.apply_interest, name='apply_interest'),
]