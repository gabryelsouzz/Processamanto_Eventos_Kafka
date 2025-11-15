import json

from django.db import DataError
from django.shortcuts import get_object_or_404
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views import View

from contas_crud.models import Conta
from pessoas_crud.models import Pessoa


@method_decorator(csrf_exempt, name='dispatch')
class ContaView(View):

    def get(self, request: HttpRequest, id_conta: int = None) -> HttpResponse:
        try:
            if id_conta:
                conta = get_object_or_404(Conta, id_conta=id_conta)
                return JsonResponse(conta.to_json())
            else:
                contas = Conta.objects.all()
                data_list = [conta.to_json() for conta in contas]
                return JsonResponse(data_list, safe=False)
        except Exception as e:
            return JsonResponse({'error': f'Erro interno do servidor:\n\n{e}'}, status=500)


    def post(self, request: HttpRequest) -> HttpResponse:
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON malformado'}, status=400)

        id_pessoa = dados.get('id_pessoa')

        if not id_pessoa:
            return JsonResponse({'error': 'O campo "id_pessoa" é obrigatório'}, status=400)

        try:
            pessoa = get_object_or_404(Pessoa, id_pessoa=id_pessoa)
        except Exception as e:
            return JsonResponse({'error': 'Pessoa não encontrada'}, status=404)

        try:
            conta = Conta(id_pessoa=pessoa)
            conta.save()
            return JsonResponse(conta.to_json(), status=201)
        except DataError as e:
            return JsonResponse({'error': f'Dados inválidos: {str(e)}'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Erro interno do servidor:\n{e}'}, status=500)


    def put(self, request: HttpRequest) -> HttpResponse:
        return JsonResponse({'error': 'Método PUT não suportado para contas'}, status=405)


    def delete(self, request: HttpRequest, id_conta: int) -> HttpResponse:
        try:
            conta = get_object_or_404(Conta, id_conta=id_conta)
        except Exception as e:
            return JsonResponse({'error': 'Conta não encontrada'}, status=404)

        try:
            conta.delete()
            return HttpResponse(status=204)
        except Exception as e:
            return JsonResponse({'error': 'Erro interno ao excluir'}, status=500)