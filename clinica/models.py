from django.db import models
from django.utils import timezone

from cadastro.models import Paciente
from accounts.models import Profissional


class Consulta(models.Model):
    class Status(models.TextChoices):
        RASCUNHO = "rascunho", "Rascunho"
        EM_VALIDACAO = "em_validacao", "Em validação"
        FINALIZADA = "finalizada", "Finalizada"
        CANCELADA = "cancelada", "Cancelada"

    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE, related_name="consultas")

    aluno = models.ForeignKey(
        Profissional,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="consultas_como_aluno",
        limit_choices_to={"tipo": "aluno"},
    )
    professor = models.ForeignKey(
        Profissional,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="consultas_como_professor",
        limit_choices_to={"tipo": "professor"},
    )

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RASCUNHO)

    # datas
    data_consulta = models.DateTimeField(auto_now_add=True)              # criado no sistema
    data_exame_inicial = models.DateTimeField(null=True, blank=True)     # quando ocorreu o exame/atendimento

    # integridade
    hash_prontuario = models.TextField(blank=True, null=True)

    # reabertura (auditável)
    reaberta_em = models.DateTimeField(null=True, blank=True)
    reaberta_por = models.ForeignKey(
        Profissional,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="consultas_reabertas",
    )
    motivo_reabertura = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Consulta {self.id} - {self.paciente}"


class Anamnese(models.Model):
    consulta = models.OneToOneField(Consulta, on_delete=models.CASCADE, related_name="anamnese")
    queixa_principal = models.TextField()
    historia_doenca_atual = models.TextField(blank=True, null=True)
    historico_medico = models.TextField(blank=True, null=True)
    historico_odontologico = models.TextField(blank=True, null=True)
    historico_farmacologico = models.TextField(blank=True, null=True)
    habitos_adicoes = models.TextField(blank=True, null=True)
    intercorrencias_saude = models.TextField(blank=True, null=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Anamnese - Consulta {self.consulta_id}"


class SinaisVitais(models.Model):
    consulta = models.OneToOneField(Consulta, on_delete=models.CASCADE, related_name="sinais_vitais")
    pressao_arterial = models.CharField(max_length=20, blank=True, null=True)
    frequencia_cardiaca = models.IntegerField(blank=True, null=True)
    frequencia_respiratoria = models.IntegerField(blank=True, null=True)
    temperatura = models.DecimalField(max_digits=4, decimal_places=1, blank=True, null=True)
    saturacao = models.IntegerField(blank=True, null=True)
    registrado_em = models.DateTimeField(auto_now_add=True)


class Linfoadenopatia(models.Model):
    consulta = models.ForeignKey(Consulta, on_delete=models.CASCADE, related_name="linfoadenopatias")
    localizacao = models.CharField(max_length=120)
    unilateral = models.BooleanField(default=False)
    bilateral = models.BooleanField(default=False)
    tamanho = models.CharField(max_length=60, blank=True, null=True)
    dolorosa = models.BooleanField(default=False)
    consistencia = models.CharField(max_length=60, blank=True, null=True)
    mobilidade = models.CharField(max_length=60, blank=True, null=True)
    observacoes = models.TextField(blank=True, null=True)
    registrado_em = models.DateTimeField(auto_now_add=True)


class ExameExtraOral(models.Model):
    consulta = models.OneToOneField(Consulta, on_delete=models.CASCADE, related_name="exame_extraoral")
    face = models.TextField(blank=True, null=True)
    assimetrias = models.TextField(blank=True, null=True)
    pele = models.TextField(blank=True, null=True)
    labios = models.TextField(blank=True, null=True)
    atm = models.TextField(blank=True, null=True)
    observacoes = models.TextField(blank=True, null=True)
    registrado_em = models.DateTimeField(auto_now_add=True)


class ExameIntraOral(models.Model):
    consulta = models.OneToOneField(Consulta, on_delete=models.CASCADE, related_name="exame_intraoral")
    mucosa_jugal = models.TextField(blank=True, null=True)
    assoalho_bucal = models.TextField(blank=True, null=True)
    lingua = models.TextField(blank=True, null=True)
    labios = models.TextField(blank=True, null=True)
    palato_duro = models.TextField(blank=True, null=True)
    palato_mole = models.TextField(blank=True, null=True)
    gengiva = models.TextField(blank=True, null=True)
    rebordo_alveolar = models.TextField(blank=True, null=True)
    orofaringe = models.TextField(blank=True, null=True)
    observacoes = models.TextField(blank=True, null=True)
    registrado_em = models.DateTimeField(auto_now_add=True)


class LesaoOral(models.Model):
    consulta = models.ForeignKey(Consulta, on_delete=models.CASCADE, related_name="lesoes_orais")
    tipo_lesao = models.CharField(max_length=60)
    localizacao = models.CharField(max_length=150)
    tamanho = models.CharField(max_length=60, blank=True, null=True)
    cor = models.CharField(max_length=60, blank=True, null=True)
    superficie = models.CharField(max_length=80, blank=True, null=True)
    limites = models.CharField(max_length=80, blank=True, null=True)
    consistencia = models.CharField(max_length=80, blank=True, null=True)
    sintomas = models.CharField(max_length=120, blank=True, null=True)
    tempo_evolucao = models.CharField(max_length=120, blank=True, null=True)
    observacoes = models.TextField(blank=True, null=True)
    registrado_em = models.DateTimeField(auto_now_add=True)


class OdontogramaItem(models.Model):
    consulta = models.ForeignKey(Consulta, on_delete=models.CASCADE, related_name="odontograma_itens")
    dente = models.CharField(max_length=10)
    face = models.CharField(max_length=10, blank=True, null=True)
    condicao = models.CharField(max_length=80)
    observacao = models.TextField(blank=True, null=True)
    registrado_em = models.DateTimeField(auto_now_add=True)


class Planejamento(models.Model):
    consulta = models.OneToOneField(Consulta, on_delete=models.CASCADE, related_name="planejamento")
    diagnostico = models.TextField(blank=True, null=True)
    objetivos = models.TextField(blank=True, null=True)
    plano_tratamento = models.TextField()

    prioridade = models.CharField(max_length=60, blank=True, null=True)

    validado = models.BooleanField(default=False)
    validado_por = models.ForeignKey(Profissional, on_delete=models.SET_NULL, null=True, blank=True)
    validado_em = models.DateTimeField(blank=True, null=True)

    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)


class Evolucao(models.Model):
    class Tipo(models.TextChoices):
        EVOLUCAO = "evolucao", "Evolução"
        ADENDO = "adendo", "Adendo"

    consulta = models.ForeignKey(Consulta, on_delete=models.CASCADE, related_name="evolucoes")
    tipo = models.CharField(max_length=20, choices=Tipo.choices, default=Tipo.EVOLUCAO)

    data_evento = models.DateTimeField(default=timezone.now)

    s = models.TextField(blank=True, null=True)
    o = models.TextField(blank=True, null=True)
    a = models.TextField(blank=True, null=True)
    p = models.TextField(blank=True, null=True)

    criado_por = models.ForeignKey(Profissional, on_delete=models.SET_NULL, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)
