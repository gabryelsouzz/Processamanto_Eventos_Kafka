from django.urls import path
from .views import PessoaView

urlpatterns = [
    path('', PessoaView.as_view(), name='pessoa_list_create'),
    path('<str:id_pessoa>/', PessoaView.as_view(), name='pessoa_detail_update')
]