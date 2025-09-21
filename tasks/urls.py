from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_tareas, name='lista_tareas'),
    path('login/', views.iniciar_sesion, name='iniciar_sesion'),
    path('logout/', views.cerrar_sesion, name='cerrar_sesion'),
    path('registro/', views.registrarse, name='registrarse'),
    path('agregar/', views.agregar_tarea, name='agregar_tarea'),
    path('tarea/<int:tarea_id>/', views.ver_editar_tarea, name='ver_editar_tarea'),
    path('completar/<int:tarea_id>/', views.completar_tarea, name='completar_tarea'),
    path('eliminar/<int:tarea_id>/', views.eliminar_tarea, name='eliminar_tarea'),
    path('registro-eliminadas/', views.registro_eliminadas, name='registro_eliminadas'),
    path('restaurar/<int:tarea_eliminada_id>/', views.restaurar_tarea, name='restaurar_tarea'),
]