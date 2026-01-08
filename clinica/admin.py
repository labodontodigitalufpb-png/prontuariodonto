from django import forms
from django.contrib import admin

from .models import (
    Consulta, Anamnese,
    SinaisVitais, ExameExtraOral, ExameIntraOral,
    Linfoadenopatia, LesaoOral, OdontogramaItem,
    Planejamento, Evolucao
)

class AnamneseForm(forms.ModelForm):
    class Meta:
        model = Anamnese
        fields = "__all__"
        widgets = {
            "queixa_principal": forms.Textarea(attrs={
                "placeholder": "Motivo pelo qual o paciente procurou o serviço (preferir registrar com as palavras do paciente).",
                "rows": 3
            }),
            "historia_doenca_atual": forms.Textarea(attrs={
                "placeholder": "Início dos sinais e sintomas: como, quando, por quê, tratamentos já realizados e evolução.",
                "rows": 5
            }),
            "historico_medico": forms.Textarea(attrs={
                "placeholder": "Doenças ativas/crônicas e tratamentos médicos em andamento ou já realizados. Incluir doenças genéticas/hereditárias.",
                "rows": 4
            }),
            "historico_odontologico": forms.Textarea(attrs={
                "placeholder": "Tratamentos odontológicos realizados e cirurgias bucais (tipo, quando, intercorrências).",
                "rows": 4
            }),
            "historico_farmacologico": forms.Textarea(attrs={
                "placeholder": "Medicações de uso contínuo (nome, dose, frequência) e alergias/reação a medicamentos.",
                "rows": 4
            }),
            "habitos_adicoes": forms.Textarea(attrs={
                "placeholder": "Hábitos/adições: quais, frequência e forma de uso (tabaco, álcool, outras substâncias).",
                "rows": 4
            }),
            "intercorrencias_saude": forms.Textarea(attrs={
                "placeholder": "Intercorrências em saúde relevantes (desmaios, crises, internações recentes, emergências).",
                "rows": 4
            }),
        }

class AnamneseInline(admin.StackedInline):
    model = Anamnese
    form = AnamneseForm
    extra = 0
    max_num = 1
    can_delete = False


# (se quiser, deixe os outros inlines aqui; não afeta o placeholder)
class SinaisVitaisInline(admin.StackedInline):
    model = SinaisVitais
    extra = 0
    max_num = 1
    can_delete = False

class ExameExtraOralInline(admin.StackedInline):
    model = ExameExtraOral
    extra = 0
    max_num = 1
    can_delete = False

class ExameIntraOralInline(admin.StackedInline):
    model = ExameIntraOral
    extra = 0
    max_num = 1
    can_delete = False

class LinfoadenopatiaInline(admin.TabularInline):
    model = Linfoadenopatia
    extra = 0

class LesaoOralInline(admin.TabularInline):
    model = LesaoOral
    extra = 0

class OdontogramaItemInline(admin.TabularInline):
    model = OdontogramaItem
    extra = 0

class PlanejamentoInline(admin.StackedInline):
    model = Planejamento
    extra = 0
    max_num = 1
    can_delete = False

class EvolucaoInline(admin.StackedInline):
    model = Evolucao
    extra = 0


@admin.register(Consulta)
class ConsultaAdmin(admin.ModelAdmin):
    list_display = ("id", "paciente", "aluno", "professor", "status", "data_consulta")
    list_filter = ("status",)

    # ✅ obrigatório para autocomplete_fields
    search_fields = (
        "paciente__nome_completo",
        "paciente__cpf",
    )

    #autocomplete_fields = ("paciente", "aluno", "professor")

    inlines = [
        AnamneseInline,
        SinaisVitaisInline,
        ExameExtraOralInline,
        ExameIntraOralInline,
        LinfoadenopatiaInline,
        LesaoOralInline,
        OdontogramaItemInline,
        PlanejamentoInline,
        EvolucaoInline,
    ]

