from django.urls import path
from .views import SaldoView

urlpatterns = [
    path('', SaldoView.as_view(), name='conta_list_create'),
    path('<int:id_conta>/', SaldoView.as_view(), name='conta_delete')
]