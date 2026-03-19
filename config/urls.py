from django.urls import path
from .views import TareaAPIView
from .views_auth import RegistroAPIView, LoginAPIView
from .views_perfil import PerfilImagenAPIView

urlpatterns = [
    path('auth/registro/', RegistroAPIView.as_view(), name='api_registro'),
    path('auth/login/', LoginAPIView.as_view(), name='api_login'),

    path('tareas/', TareaAPIView.as_view(), name='api_tareas'),
    path('tareas/<str:tarea_id>/', TareaAPIView.as_view(), name='api_tarea_detalle'),

    path('profile/image/', PerfilImagenAPIView.as_view(), name='api_profile_image'),
]