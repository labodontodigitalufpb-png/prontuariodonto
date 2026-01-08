from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

class Profissional(models.Model):
    class Tipo(models.TextChoices):
        ADMIN = "admin", "Admin"
        PROFESSOR = "professor", "Professor"
        ALUNO = "aluno", "Aluno"
        TECNICO = "tecnico", "Técnico"
        RECEPCAO = "recepcao", "Recepção"

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profissional")
    nome = models.CharField(max_length=200)
    cro = models.CharField(max_length=50, blank=True, null=True)
    tipo = models.CharField(max_length=20, choices=Tipo.choices)

    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.nome} ({self.tipo})"


from django.db import models

from django.db import models

class Paciente(models.Model):
    nome_completo = models.CharField(max_length=255)
    cpf = models.CharField(max_length=20, blank=True, null=True)
    data_nascimento = models.DateField(blank=True, null=True)
    sexo = models.CharField(max_length=1, blank=True, null=True)
    telefone = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    endereco = models.TextField(blank=True, null=True)
    ativo = models.BooleanField(default=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.nome_completo
    



