# pr_minibanco/models.py
from django.db import models
from django.contrib.auth.models import User

class Cuenta(models.Model):
    """
    Representa una cuenta bancaria (Ahorros o Corriente)
    asociada a un cliente (User).
    """
    
    TIPO_CUENTA_CHOICES = [
        ('AHO', 'Ahorros'),
        ('CTE', 'Corriente'),
        ('CDT', 'CDT'),
    ]

    cliente = models.ForeignKey(User, on_delete=models.CASCADE, related_name='cuentas')
    
    # --- CAMBIOS AQUÍ ---
    # Hacemos que el campo no sea editable y pueda estar en blanco
    # temporalmente, ya que lo generaremos después de guardar.
    numero_cuenta = models.CharField(
        max_length=20, 
        unique=True, 
        editable=False,  # <-- El usuario no puede editarlo
        blank=True,      # <-- Puede estar en blanco al crear
        help_text="Número único de la cuenta (generado automáticamente)"
    )
    # --- FIN DE CAMBIOS ---
    
    tipo_cuenta = models.CharField(
        max_length=3,
        choices=TIPO_CUENTA_CHOICES,
        default='AHO',
        help_text="Tipo de cuenta (Ahorros o Corriente)"
    )
    
    saldo = models.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        default=0.00,
        help_text="Saldo disponible"
    )
    
    fecha_apertura = models.DateTimeField(auto_now_add=True, help_text="Fecha de creación de la cuenta")

    def __str__(self):
        # Asegurarnos de que muestre el número de cuenta si existe
        num_cta = self.numero_cuenta if self.numero_cuenta else f"ID({self.id})"
        return f"{self.get_tipo_cuenta_display()} N° {num_cta} - ({self.cliente.username})"

    # --- MÉTODO NUEVO PARA GENERAR EL NÚMERO ---
    def save(self, *args, **kwargs):
        # 'self._state.adding' es True solo la primera vez que se crea el objeto
        es_nuevo = self._state.adding
        
        # Guardamos el objeto primero (esto es lo que genera un 'id')
        super().save(*args, **kwargs)
        
        # Si es nuevo Y todavía no tiene un numero_cuenta
        if es_nuevo and not self.numero_cuenta:
            # Creamos el número de cuenta usando el 'id'
            # 'f"CTA-{self.id:06d}"' formatea el id (ej. 1) como 'CTA-000001'
            self.numero_cuenta = f"CTA-{self.id:06d}"
            # Volvemos a guardar, pero solo actualizando este campo
            # para evitar bucles.
            super(Cuenta, self).save(update_fields=['numero_cuenta'])

# ... (El modelo Movimiento queda igual) ...
class Movimiento(models.Model):
    # ... (sin cambios) ...
    cuenta = models.ForeignKey(Cuenta, on_delete=models.CASCADE, related_name='movimientos')
    
    TIPO_MOVIMIENTO_CHOICES = [
        ('DEP', 'Depósito'),
        ('RET', 'Retiro'),
        ('T_E', 'Transferencia Entrante'),
        ('T_S', 'Transferencia Saliente'),
    ]
    
    tipo_movimiento = models.CharField(
        max_length=3,
        choices=TIPO_MOVIMIENTO_CHOICES
    )
    
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    
    fecha = models.DateTimeField(auto_now_add=True)
    
    descripcion = models.TextField(blank=True, null=True, help_text="Descripción opcional del movimiento")

    def __str__(self):
        return f"[{self.fecha.strftime('%Y-%m-%d')}] {self.get_tipo_movimiento_display()} - ${self.monto}"

    class Meta:
        ordering = ['-fecha']