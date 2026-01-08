
from django.contrib import admin
from .models import Paciente

@admin.register(Paciente)
class PacienteAdmin(admin.ModelAdmin):
    search_fields = ("nome_completo", "cpf", "email", "telefone")


