from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User
from datetime import timedelta

class Tarea(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    completada = models.BooleanField(default=False)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_completada = models.DateTimeField(null=True, blank=True)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    
    def __str__(self):
        return self.titulo
    
    def save(self, *args, **kwargs):
        if self.completada and not self.fecha_completada:
            self.fecha_completada = timezone.now()
        elif not self.completada and self.fecha_completada:
            self.fecha_completada = None
        super().save(*args, **kwargs)
    
    def debe_eliminarse_automaticamente(self):
        if self.completada and self.fecha_completada:
            return timezone.now() > self.fecha_completada + timedelta(days=60)
        return False
    
    class Meta:
        ordering = ['-fecha_creacion']

class TareaEliminada(models.Model):
    titulo = models.CharField(max_length=200)
    descripcion = models.TextField(blank=True)
    fecha_creacion = models.DateTimeField()
    fecha_completada = models.DateTimeField(null=True, blank=True)
    fecha_eliminacion = models.DateTimeField(auto_now_add=True)
    motivo_eliminacion = models.CharField(max_length=20, choices=[
        ('manual', 'Eliminación Manual'),
        ('automatica', 'Eliminación Automática (60 días)')
    ])
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.titulo} - {self.get_motivo_eliminacion_display()}"
    
    class Meta:
        ordering = ['-fecha_eliminacion']
        verbose_name = "Tarea Eliminada"
        verbose_name_plural = "Registro de Tareas Eliminadas"