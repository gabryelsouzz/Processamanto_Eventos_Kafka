import json

from django.db import DataError
from django.shortcuts import get_object_or_404
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views import View

from contas_crud.models import Conta
from saldo_crud.models import Saldo


@method_decorator(csrf_exempt, name='dispatch')
class SaldoView(View):

    def get(self, request: HttpRequest, id_conta: int = None) -> HttpResponse:
        try:
            if id_conta:
                conta = get_object_or_404(Saldo, id_conta=id_conta)
                return JsonResponse(conta.to_json())
            else:
                return JsonResponse({"error": "O parâmetro 'id_conta' é obrigatório."}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Erro interno do servidor:\n\n{e}'}, status=500)


    def post(self, request: HttpRequest) -> HttpResponse:
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON malformado'}, status=400)

        id_conta = dados.get('id_conta')

        if not id_conta:
            return JsonResponse({'error': 'O campo "id_conta" é obrigatório'}, status=400)

        try:
            conta = get_object_or_404(Conta, id_conta=id_conta)
        except Exception as e:
            return JsonResponse({'error': 'Conta não encontrada'}, status=404)

        try:
            saldo = Saldo(id_conta=conta)
            saldo.save()
            return JsonResponse(conta.to_json(), status=201)
        except DataError as e:
            return JsonResponse({'error': f'Dados inválidos: {str(e)}'}, status=400)
        except Exception as e:
            return JsonResponse({'error': f'Erro interno do servidor:\n{e}'}, status=500)


    def put(self, request: HttpRequest) -> HttpResponse:
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON malformado'}, status=400)

        id_conta = dados.get('id_conta')
        diferenca_saldo = dados.get('diferenca_saldo')

        if not id_conta or not diferenca_saldo:
            return JsonResponse({'error': 'Os campos "id_conta" e "diferenca_saldo" são obrigatórios'}, status=400)

        try:
            saldo = get_object_or_404(Saldo, id_conta=id_conta)
        except Exception as e:
            return JsonResponse({'error': 'Saldo não encontrado'}, status=404)

        try:
            saldo.saldo += diferenca_saldo
            saldo.save()
            return JsonResponse(saldo.to_json(), status=200)
        except DataError as e:
            return JsonResponse({'error': f'Dados inválidos: {str(e)}'}, status=400)


    def delete(self, request: HttpRequest, id_conta: int) -> HttpResponse:
        return JsonResponse({'error': 'Método DELETE não suportado.'}, status=405)