from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.utils import timezone
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from datetime import timedelta
from .models import Tarea, TareaEliminada

# Vistas de autenticación
def iniciar_sesion(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('lista_tareas')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos')
    
    return render(request, 'tasks/login.html')

def cerrar_sesion(request):
    logout(request)
    return redirect('iniciar_sesion')

def registrarse(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        password_confirm = request.POST['password_confirm']
        
        if password != password_confirm:
            messages.error(request, 'Las contraseñas no coinciden')
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'El usuario ya existe')
        else:
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect('lista_tareas')
    
    return render(request, 'tasks/registro.html')

# Vistas de tareas (protegidas con login)
@login_required
def lista_tareas(request):
    eliminar_tareas_automaticamente(request.user)
    
    filtro = request.GET.get('filtro', 'todas')
    
    if filtro == 'pendientes':
        tareas = Tarea.objects.filter(usuario=request.user, completada=False)
    elif filtro == 'completadas':
        tareas = Tarea.objects.filter(usuario=request.user, completada=True)
    else:
        tareas = Tarea.objects.filter(usuario=request.user)
    
    contexto = {
        'tareas': tareas,
        'filtro_actual': filtro,
    }
    
    return render(request, 'tasks/lista_tareas.html', contexto)

@login_required
def agregar_tarea(request):
    if request.method == 'POST':
        titulo = request.POST['titulo']
        descripcion = request.POST.get('descripcion', '')
        Tarea.objects.create(titulo=titulo, descripcion=descripcion, usuario=request.user)
        return redirect('lista_tareas')
    return render(request, 'tasks/agregar_tarea.html')

@login_required
def completar_tarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id, usuario=request.user)
    tarea.completada = not tarea.completada
    tarea.save()
    return redirect('lista_tareas')

@login_required
def eliminar_tarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id, usuario=request.user)
    
    TareaEliminada.objects.create(
        titulo=tarea.titulo,
        descripcion=tarea.descripcion,
        fecha_creacion=tarea.fecha_creacion,
        fecha_completada=tarea.fecha_completada,
        motivo_eliminacion='manual',
        usuario=request.user
    )
    
    tarea.delete()
    return redirect('lista_tareas')

@login_required
def ver_editar_tarea(request, tarea_id):
    tarea = get_object_or_404(Tarea, id=tarea_id, usuario=request.user)
    
    if request.method == 'POST':
        tarea.titulo = request.POST['titulo']
        tarea.descripcion = request.POST.get('descripcion', '')
        tarea.save()
        return redirect('lista_tareas')
    
    return render(request, 'tasks/ver_editar_tarea.html', {'tarea': tarea})

@login_required
def registro_eliminadas(request):
    tareas_eliminadas = TareaEliminada.objects.filter(usuario=request.user)
    return render(request, 'tasks/registro_eliminadas.html', {'tareas_eliminadas': tareas_eliminadas})

@login_required
def restaurar_tarea(request, tarea_eliminada_id):
    tarea_eliminada = get_object_or_404(TareaEliminada, id=tarea_eliminada_id, usuario=request.user)
    
    Tarea.objects.create(
        titulo=tarea_eliminada.titulo,
        descripcion=tarea_eliminada.descripcion,
        completada=False,
        usuario=request.user
    )
    
    tarea_eliminada.delete()
    return redirect('lista_tareas')

def eliminar_tareas_automaticamente(usuario):
    tareas_para_eliminar = Tarea.objects.filter(
        usuario=usuario,
        completada=True,
        fecha_completada__isnull=False,
        fecha_completada__lt=timezone.now() - timedelta(days=60)
    )
    
    for tarea in tareas_para_eliminar:
        TareaEliminada.objects.create(
            titulo=tarea.titulo,
            descripcion=tarea.descripcion,
            fecha_creacion=tarea.fecha_creacion,
            fecha_completada=tarea.fecha_completada,
            motivo_eliminacion='automatica',
            usuario=usuario
        )
    
    tareas_para_eliminar.delete()