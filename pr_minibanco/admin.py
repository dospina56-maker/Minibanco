from django.contrib import admin
from .models import Cuenta, Movimiento  # Importa tus modelos

# Register your models here.

# Esto le dice a Django que muestre "Cuenta" y "Movimiento"
# en el panel de administración.
admin.site.register(Cuenta)
admin.site.register(Movimiento)