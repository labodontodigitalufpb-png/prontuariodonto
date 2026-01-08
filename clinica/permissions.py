from rest_framework.permissions import BasePermission, SAFE_METHODS
from accounts.models import Profissional
from .models import Consulta

def get_profissional(user):
    # user.profissional vem do related_name no OneToOneField
    return getattr(user, "profissional", None)

class IsProfessorOrAlunoVinculado(BasePermission):
    """
    - Professor: acessa consulta se for professor dela
    - Aluno: acessa consulta se for aluno dela
    - Admin: acesso total
    """

    def has_object_permission(self, request, view, obj: Consulta):
        prof = get_profissional(request.user)
        if not prof:
            return False

        if prof.tipo == Profissional.Tipo.ADMIN:
            return True

        if prof.tipo == Profissional.Tipo.PROFESSOR:
            return obj.professor_id == prof.id

        if prof.tipo == Profissional.Tipo.ALUNO:
            return obj.aluno_id == prof.id

        # técnico/recepção: por enquanto negado (podemos abrir parcialmente depois)
        return False


class ReadOnlyIfFinalizada(BasePermission):
    """
    Se a consulta estiver FINALIZADA, bloqueia alterações (PUT/PATCH/DELETE).
    Mantém GET liberado para quem já tem acesso.
    """
    def has_object_permission(self, request, view, obj: Consulta):
        if request.method in SAFE_METHODS:
            return True
        return obj.status != Consulta.Status.FINALIZADA
