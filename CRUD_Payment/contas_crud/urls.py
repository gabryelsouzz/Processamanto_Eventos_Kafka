from django.urls import path
from .views import ContaView

urlpatterns = [
    path('', ContaView.as_view(), name='conta_list_create'),
    path('<int:id_conta>/', ContaView.as_view(), name='conta_delete')
]