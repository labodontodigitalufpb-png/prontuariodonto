from django.shortcuts import render

# Create your views here.
from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from .models import Consulta
from .serializers import ConsultaSerializer
from .permissions import IsProfessorOrAlunoVinculado, ReadOnlyIfFinalizada
from accounts.models import Profissional

class ConsultaViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultaSerializer
    permission_classes = [IsAuthenticated, IsProfessorOrAlunoVinculado, ReadOnlyIfFinalizada]

    def get_queryset(self):
        prof = getattr(self.request.user, "profissional", None)
        if not prof:
            return Consulta.objects.none()

        if prof.tipo == Profissional.Tipo.ADMIN:
            return Consulta.objects.all().order_by("-data_consulta")

        if prof.tipo == Profissional.Tipo.PROFESSOR:
            return Consulta.objects.filter(professor=prof).order_by("-data_consulta")

        if prof.tipo == Profissional.Tipo.ALUNO:
            return Consulta.objects.filter(aluno=prof).order_by("-data_consulta")

        return Consulta.objects.none()
import hashlib, json
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status as http_status

class ConsultaViewSet(viewsets.ModelViewSet):
    ...
    @action(detail=True, methods=["post"])
    def finalizar(self, request, pk=None):
        consulta = self.get_object()
        prof = getattr(request.user, "profissional", None)

        # só professor da consulta (ou admin) pode finalizar
        if not prof or (prof.tipo not in [Profissional.Tipo.PROFESSOR, Profissional.Tipo.ADMIN]):
            return Response({"detail": "Apenas professor/admin pode finalizar."}, status=http_status.HTTP_403_FORBIDDEN)

        if prof.tipo == Profissional.Tipo.PROFESSOR and consulta.professor_id != prof.id:
            return Response({"detail": "Você não é o professor responsável desta consulta."}, status=http_status.HTTP_403_FORBIDDEN)

        # gera hash do prontuário (MVP: hash do JSON da consulta)
        payload = ConsultaSerializer(consulta).data
        raw = json.dumps(payload, sort_keys=True).encode("utf-8")
        consulta.hash_prontuario = hashlib.sha256(raw).hexdigest()

        consulta.status = consulta.Status.FINALIZADA
        consulta.save(update_fields=["hash_prontuario", "status"])

        return Response({"detail": "Consulta finalizada.", "hash": consulta.hash_prontuario})


from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status as http_status
from django.utils import timezone
import hashlib, json

from accounts.models import Profissional
from .models import (
    Consulta, Anamnese, SinaisVitais, Linfoadenopatia,
    ExameExtraOral, ExameIntraOral, LesaoOral,
    OdontogramaItem, Planejamento, Evolucao
)
from .serializers import (
    ConsultaSerializer, AnamneseSerializer, SinaisVitaisSerializer,
    LinfoadenopatiaSerializer, ExameExtraOralSerializer, ExameIntraOralSerializer,
    LesaoOralSerializer, OdontogramaItemSerializer, PlanejamentoSerializer, EvolucaoSerializer
)
from .permissions import IsProfessorOrAlunoVinculado, ReadOnlyIfFinalizada
from rest_framework.permissions import IsAuthenticated


class ConsultaViewSet(viewsets.ModelViewSet):
    serializer_class = ConsultaSerializer
    permission_classes = [IsAuthenticated, IsProfessorOrAlunoVinculado, ReadOnlyIfFinalizada]

    def get_queryset(self):
        prof = getattr(self.request.user, "profissional", None)
        if not prof:
            return Consulta.objects.none()

        if prof.tipo == Profissional.Tipo.ADMIN:
            return Consulta.objects.all().order_by("-data_consulta")

        if prof.tipo == Profissional.Tipo.PROFESSOR:
            return Consulta.objects.filter(professor=prof).order_by("-data_consulta")

        if prof.tipo == Profissional.Tipo.ALUNO:
            return Consulta.objects.filter(aluno=prof).order_by("-data_consulta")

        return Consulta.objects.none()

    # ---------- ANAMNESE (PUT 1:1) ----------
    @action(detail=True, methods=["put", "get"])
    def anamnese(self, request, pk=None):
        consulta = self.get_object()
        obj, _ = Anamnese.objects.get_or_create(consulta=consulta)

        if request.method == "GET":
            return Response(AnamneseSerializer(obj).data)

        ser = AnamneseSerializer(obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    # ---------- SINAIS VITAIS ----------
    @action(detail=True, methods=["put", "get"])
    def sinais_vitais(self, request, pk=None):
        consulta = self.get_object()
        obj, _ = SinaisVitais.objects.get_or_create(consulta=consulta)

        if request.method == "GET":
            return Response(SinaisVitaisSerializer(obj).data)

        ser = SinaisVitaisSerializer(obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    # ---------- EXAME EXTRA/INTRA ----------
    @action(detail=True, methods=["put", "get"])
    def exame_extraoral(self, request, pk=None):
        consulta = self.get_object()
        obj, _ = ExameExtraOral.objects.get_or_create(consulta=consulta)

        if request.method == "GET":
            return Response(ExameExtraOralSerializer(obj).data)

        ser = ExameExtraOralSerializer(obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    @action(detail=True, methods=["put", "get"])
    def exame_intraoral(self, request, pk=None):
        consulta = self.get_object()
        obj, _ = ExameIntraOral.objects.get_or_create(consulta=consulta)

        if request.method == "GET":
            return Response(ExameIntraOralSerializer(obj).data)

        ser = ExameIntraOralSerializer(obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    # ---------- LINFOADENOPATIA (LISTA) ----------
    @action(detail=True, methods=["get", "post"])
    def linfoadenopatias(self, request, pk=None):
        consulta = self.get_object()

        if request.method == "GET":
            qs = consulta.linfoadenopatias.all().order_by("-registrado_em")
            return Response(LinfoadenopatiaSerializer(qs, many=True).data)

        ser = LinfoadenopatiaSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save(consulta=consulta)
        return Response(ser.data, status=http_status.HTTP_201_CREATED)

    # ---------- LESÕES (LISTA) ----------
    @action(detail=True, methods=["get", "post"])
    def lesoes(self, request, pk=None):
        consulta = self.get_object()

        if request.method == "GET":
            qs = consulta.lesoes_orais.all().order_by("-registrado_em")
            return Response(LesaoOralSerializer(qs, many=True).data)

        ser = LesaoOralSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save(consulta=consulta)
        return Response(ser.data, status=http_status.HTTP_201_CREATED)

    # ---------- ODONTOGRAMA (LISTA + BATCH) ----------
    @action(detail=True, methods=["get", "post"])
    def odontograma(self, request, pk=None):
        consulta = self.get_object()

        if request.method == "GET":
            qs = consulta.odontograma_itens.all().order_by("-registrado_em")
            return Response(OdontogramaItemSerializer(qs, many=True).data)

        # aceita 1 item ou lista de itens
        payload = request.data
        if isinstance(payload, list):
            created = []
            for item in payload:
                ser = OdontogramaItemSerializer(data=item)
                ser.is_valid(raise_exception=True)
                created.append(ser.save(consulta=consulta))
            return Response(OdontogramaItemSerializer(created, many=True).data, status=http_status.HTTP_201_CREATED)

        ser = OdontogramaItemSerializer(data=payload)
        ser.is_valid(raise_exception=True)
        ser.save(consulta=consulta)
        return Response(ser.data, status=http_status.HTTP_201_CREATED)

    # ---------- PLANEJAMENTO (PUT/GET 1:1) ----------
    @action(detail=True, methods=["put", "get"])
    def planejamento(self, request, pk=None):
        consulta = self.get_object()
        obj, _ = Planejamento.objects.get_or_create(consulta=consulta, defaults={"plano_tratamento": ""})

        if request.method == "GET":
            return Response(PlanejamentoSerializer(obj).data)

        ser = PlanejamentoSerializer(obj, data=request.data, partial=True)
        ser.is_valid(raise_exception=True)
        ser.save()
        return Response(ser.data)

    # validar planejamento (somente professor/admin)
    @action(detail=True, methods=["post"])
    def validar_planejamento(self, request, pk=None):
        consulta = self.get_object()
        prof = getattr(request.user, "profissional", None)

        if not prof or prof.tipo not in [Profissional.Tipo.PROFESSOR, Profissional.Tipo.ADMIN]:
            return Response({"detail": "Apenas professor/admin pode validar."}, status=http_status.HTTP_403_FORBIDDEN)

        if prof.tipo == Profissional.Tipo.PROFESSOR and consulta.professor_id != prof.id:
            return Response({"detail": "Você não é o professor responsável desta consulta."}, status=http_status.HTTP_403_FORBIDDEN)

        obj, _ = Planejamento.objects.get_or_create(consulta=consulta, defaults={"plano_tratamento": ""})
        obj.validado = True
        obj.validado_por = prof
        obj.validado_em = timezone.now()
        obj.save()
        return Response({"detail": "Planejamento validado."})

    # ---------- EVOLUÇÕES ----------
    @action(detail=True, methods=["get", "post"])
    def evolucoes(self, request, pk=None):
        consulta = self.get_object()

        if request.method == "GET":
            qs = consulta.evolucoes.all().order_by("-criado_em")
            return Response(EvolucaoSerializer(qs, many=True).data)

        prof = getattr(request.user, "profissional", None)
        ser = EvolucaoSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save(consulta=consulta, criado_por=prof, tipo=Evolucao.Tipo.EVOLUCAO)
        return Response(ser.data, status=http_status.HTTP_201_CREATED)

    # adendo permitido mesmo se finalizada
    @action(detail=True, methods=["post"])
    def adendo(self, request, pk=None):
        consulta = self.get_object()
        prof = getattr(request.user, "profissional", None)

        ser = EvolucaoSerializer(data=request.data)
        ser.is_valid(raise_exception=True)
        ser.save(consulta=consulta, criado_por=prof, tipo=Evolucao.Tipo.ADENDO)
        return Response(ser.data, status=http_status.HTTP_201_CREATED)

    # ---------- FINALIZAR (somente professor/admin) ----------
    @action(detail=True, methods=["post"])
    def finalizar(self, request, pk=None):
        consulta = self.get_object()
        prof = getattr(request.user, "profissional", None)

        if not prof or prof.tipo not in [Profissional.Tipo.PROFESSOR, Profissional.Tipo.ADMIN]:
            return Response({"detail": "Apenas professor/admin pode finalizar."}, status=http_status.HTTP_403_FORBIDDEN)

        if prof.tipo == Profissional.Tipo.PROFESSOR and consulta.professor_id != prof.id:
            return Response({"detail": "Você não é o professor responsável desta consulta."}, status=http_status.HTTP_403_FORBIDDEN)

        payload = ConsultaSerializer(consulta).data
        raw = json.dumps(payload, sort_keys=True).encode("utf-8")
        consulta.hash_prontuario = hashlib.sha256(raw).hexdigest()
        consulta.status = Consulta.Status.FINALIZADA
        consulta.save(update_fields=["hash_prontuario", "status"])

        return Response({"detail": "Consulta finalizada.", "hash": consulta.hash_prontuario})

from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone

@action(detail=True, methods=["post"])
def reabrir(self, request, pk=None):
    consulta = self.get_object()
    prof = getattr(request.user, "profissional", None)

    if not prof or prof.tipo not in ["professor", "admin"]:
        return Response(
            {"detail": "Apenas professor ou admin pode reabrir a consulta."},
            status=status.HTTP_403_FORBIDDEN
        )

    if consulta.status != Consulta.Status.FINALIZADA:
        return Response(
            {"detail": "Consulta não está finalizada."},
            status=status.HTTP_400_BAD_REQUEST
        )

    motivo = request.data.get("motivo")
    if not motivo:
        return Response(
            {"detail": "Informe o motivo da reabertura."},
            status=status.HTTP_400_BAD_REQUEST
        )

    consulta.status = Consulta.Status.RASCUNHO
    consulta.reaberta_em = timezone.now()
    consulta.reaberta_por = prof
    consulta.motivo_reabertura = motivo
    consulta.save()

    return Response({"detail": "Consulta reaberta com sucesso."})
