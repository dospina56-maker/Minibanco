from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Cuenta, Movimiento
from decimal import Decimal
from django.contrib.auth.models import User # Importamos User

# --- Vista de Registro ---
def registro_view(request):
    if request.method == 'POST':
        # Los datos del formulario de RegistroClientes.html
        # Asumimos que los campos se llaman: 'identificacion', 'nombres', 'clave'
        
        identificacion = request.POST.get('identificacion')
        nombres = request.POST.get('nombres_completos')
        clave = request.POST.get('clave')

        # Dividimos nombres y apellidos
        try:
            first_name, last_name = nombres.split(' ', 1)
        except ValueError:
            first_name = nombres
            last_name = ""

        # Creamos el usuario
        try:
            user = User.objects.create_user(
                username=identificacion,  # Usamos 'identificacion' como 'username'
                password=clave,
                first_name=first_name,
                last_name=last_name
            )
            user.save()
            messages.success(request, '¡Usuario registrado! Ahora puedes iniciar sesión.')
            return redirect('login')
        except Exception as e:
            messages.error(request, f'Error al registrar: {e}')
            return redirect('registro')

    # Si es GET, solo mostramos la página de registro
    return render(request, 'RegistroClientes.html')

# --- Vista de Inicio de Sesión ---
def login_view(request):
    if request.method == 'POST':
        # Los datos del formulario de InicioSesion.html
        # Asumimos que se llaman: 'identificacion', 'clave'
        identificacion = request.POST.get('identificacion')
        clave = request.POST.get('clave')

        # Autenticamos al usuario
        user = authenticate(request, username=identificacion, password=clave)
        
        if user is not None:
            login(request, user)
            return redirect('home') # Lo enviamos al Home
        else:
            messages.error(request, 'Identificación o clave incorrectos.')
            return redirect('login')

    # Si es GET, solo mostramos la página de login
    return render(request, 'InicioSesion.html')

# --- Vista de Cerrar Sesión ---
def logout_view(request):
    logout(request)
    messages.info(request, 'Has cerrado sesión.')
    return redirect('login') # Lo enviamos de nuevo al login

# --- Vista de Home ---
@login_required
def home_view(request):
    # 1. Buscamos TODAS las cuentas del usuario logueado
    cuentas_del_usuario = request.user.cuentas.all()
    
    # 2. Las pasamos al template a través del contexto
    contexto = {
        'lista_cuentas': cuentas_del_usuario
    }
    return render(request, 'Home.html', contexto)

# --- Vista de Apertura de Cuentas ---

@login_required
def apertura_view(request):
    if request.method == 'POST':
        # --- LÓGICA POST (Sin cambios) ---
        # Esta parte no cambia. Sigue sin esperar un 'id_cuenta'
        # del formulario.
        tipo_cuenta = request.POST.get('tipo_cuenta') # 'AHO' o 'CTE'

        try:
            nueva_cuenta = Cuenta.objects.create(
                cliente=request.user,
                tipo_cuenta=tipo_cuenta,
                saldo=0.00 
            )
            # El modelo .save() habrá generado el numero_cuenta automáticamente
            messages.success(request, f'¡Cuenta {nueva_cuenta.numero_cuenta} creada exitosamente!')
            return redirect('home')
        except Exception as e:
            messages.error(request, f'Error al crear la cuenta: {e}')

      
    # 1. Buscamos la última cuenta creada por su 'id'
    last_account = Cuenta.objects.order_by('-id').first()
    
    # 2. Calculamos el siguiente 'id'
    if last_account:
        next_id = last_account.id + 1
    else:
        next_id = 1
        
    proximo_numero_cuenta = f"CTA-{next_id:06d}"
    
    contexto = {
        'proximo_numero_cuenta': proximo_numero_cuenta
    }
    
    return render(request, 'AperturaCuentas.html', contexto)

# --- Vista de Movimientos y Saldos ---
def movimientos_view(request, cuenta_id):
    
    # 2. Buscamos la cuenta específica (y nos aseguramos de que sea del usuario)
    # get_object_or_404 es una forma segura de buscar un objeto.
    # Si no lo encuentra, muestra un error 404.
    cuenta = get_object_or_404(Cuenta, id=cuenta_id, cliente=request.user)

    # El 'try/except' que teníamos antes ya no es necesario
    
    if request.method == 'POST':
        valor_str = request.POST.get('valor')
        valor = Decimal(valor_str) 

        if 'consignar_btn' in request.POST:
            cuenta.saldo += valor
            cuenta.save()
            Movimiento.objects.create(cuenta=cuenta, tipo_movimiento='DEP', monto=valor, descripcion='Consignación')
            messages.success(request, f'Consignación de ${valor} exitosa.')
        
        elif 'retirar_btn' in request.POST:
            if cuenta.saldo >= valor:
                cuenta.saldo -= valor
                cuenta.save()
                Movimiento.objects.create(cuenta=cuenta, tipo_movimiento='RET', monto=valor, descripcion='Retiro')
                messages.success(request, f'Retiro de ${valor} exitoso.')
            else:
                messages.error(request, 'Fondos insuficientes.')
        
        # 3. Redirigimos a la *misma* página de movimientos (con el ID)
        return redirect('movimientos', cuenta_id=cuenta.id) 

    # Si es GET, cargamos los movimientos de esa cuenta específica
    movimientos = cuenta.movimientos.all() 

    contexto = {
        'cuenta': cuenta,
        'movimientos_list': movimientos
    }
    return render(request, 'Movimientos.html', contexto)