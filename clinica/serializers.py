from rest_framework import serializers
from .models import (
    Consulta, Anamnese, SinaisVitais, Linfoadenopatia,
    ExameExtraOral, ExameIntraOral, LesaoOral,
    OdontogramaItem, Planejamento, Evolucao
)

class ConsultaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Consulta
        fields = "__all__"

class AnamneseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Anamnese
        fields = "__all__"
        read_only_fields = ["consulta"]

class SinaisVitaisSerializer(serializers.ModelSerializer):
    class Meta:
        model = SinaisVitais
        fields = "__all__"
        read_only_fields = ["consulta"]

class LinfoadenopatiaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Linfoadenopatia
        fields = "__all__"
        read_only_fields = ["consulta"]

class ExameExtraOralSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExameExtraOral
        fields = "__all__"
        read_only_fields = ["consulta"]

class ExameIntraOralSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExameIntraOral
        fields = "__all__"
        read_only_fields = ["consulta"]

class LesaoOralSerializer(serializers.ModelSerializer):
    class Meta:
        model = LesaoOral
        fields = "__all__"
        read_only_fields = ["consulta"]

class OdontogramaItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OdontogramaItem
        fields = "__all__"
        read_only_fields = ["consulta"]

class PlanejamentoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Planejamento
        fields = "__all__"
        read_only_fields = ["consulta", "validado", "validado_por", "validado_em"]

class EvolucaoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Evolucao
        fields = "__all__"
        read_only_fields = ["consulta", "criado_por", "criado_em"]
