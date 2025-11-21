from django.urls import path
from . import views
from django.contrib import admin

urlpatterns = [
    # --- URL DEL PANEL DE ADMIN ---
    path('admin/', admin.site.urls),

    # --- Autenticación ---
    path('registro/', views.registro_view, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    

    # --- Aplicación Principal ---
    path('', views.home_view, name='home'), # La página principal (Home.html)
    
    path('apertura-cuenta/', views.apertura_view, name='apertura'),
    path('cuenta/<int:cuenta_id>/movimientos/', views.movimientos_view, name='movimientos'),
    
    # --- Rutas para acciones (Consignar/Retirar) ---
    # Usaremos la misma vista 'movimientos_view' para manejar esto
]