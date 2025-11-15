import json

from django.db import DataError
from django.shortcuts import get_object_or_404
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.views import View

from pessoas_crud.models import Pessoa


@method_decorator(csrf_exempt, name='dispatch')
class PessoaView(View):

    def get(self, request: HttpRequest, id_pessoa: str = None) -> HttpResponse:
        try:
            if id_pessoa:
                pessoa = get_object_or_404(Pessoa, id_pessoa=id_pessoa)
                return JsonResponse(pessoa.to_json())
            else:
                pessoas = Pessoa.objects.all()
                data_list = [pessoa.to_json() for pessoa in pessoas]
                return JsonResponse(data_list, safe=False)
        except Exception as e:
            return JsonResponse({'error': f'Erro interno do servidor:\n\n{e}'}, status=500)


    def post(self, request: HttpRequest) -> HttpResponse:
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON malformado'}, status=400)

        nome = dados.get('nome')
        id_pessoa = dados.get('id_pessoa')

        if not nome or not id_pessoa:
            return JsonResponse({'error': 'Os campos "nome" e "id_pessoa" são obrigatórios'}, status=400)

        try:
            pessoa: Pessoa = Pessoa.objects.get(id_pessoa=id_pessoa)
            return JsonResponse({'error': f'Já existe uma pessoa com o id_pessoa "{id_pessoa}"'}, status=409)
        except Pessoa.DoesNotExist:
            pass

        try:
            pessoa = Pessoa(nome=nome, id_pessoa=id_pessoa)
            pessoa.save()
            return JsonResponse(pessoa.to_json(), status=201)
        except DataError as e:
            return JsonResponse({'error': f'Dados inválidos: {str(e)}'}, status=400)
        except Exception as e:
            return JsonResponse({'error': 'Erro interno do servidor'}, status=500)


    def put(self, request: HttpRequest, id_pessoa: str) -> HttpResponse:
        try:
            dados = json.loads(request.body)
        except json.JSONDecodeError:
            return JsonResponse({'error': 'JSON malformado'}, status=400)

        pessoa = get_object_or_404(Pessoa, id_pessoa=id_pessoa)

        try:
            if 'nome' in dados:
                pessoa.nome = dados['nome']
            pessoa.save()
            return JsonResponse(pessoa.to_json())
        except DataError as e:
            return JsonResponse({'error': f'Dados inválidos: {str(e)}'}, status=400)
        except Exception as e:
            return JsonResponse({'error': 'Erro interno do servidor'}, status=500)


    def delete(self, request: HttpRequest, id_pessoa: str) -> HttpResponse:
        try:
            pessoa = get_object_or_404(Pessoa, id_pessoa=id_pessoa)
        except Exception as e:
            return JsonResponse({'error': 'Pessoa não encontrada'}, status=404)

        try:
            pessoa.delete()
            return HttpResponse(status=204)
        except Exception as e:
            return JsonResponse({'error': 'Erro interno ao excluir'}, status=500)