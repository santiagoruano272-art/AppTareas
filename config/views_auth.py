from rest_framework.response import Response
import requests
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .serializars import TareaSerializer
from api_tareas.firebase_config import getFirestore_client
from firebase_admin import firestore
from api_tareas.authentication import FirebaseAuthentication
from firebase_admin import auth
import os



db = getFirestore_client()


class RegistroAPIView(APIView):
    """
    Endpoint publico para registrar un nuevo User
    """

    # El guarda no requiere el JWT para acceder
    # No se requiere autenticacion para acceder a este endpoint
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        """
        Registrar un nuevo User
        """

        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response({'error': 'Faltan datos requeridos'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Verificar si el usuario ya existe
        user_ref = db.collection('users').document(email)
        if user_ref.get().exists:
            return Response({'error': 'El usuario ya existe'}, status=status.HTTP_400_BAD_REQUEST)
        
        try: 
            user = auth.create_user(email=email, password= password)
            db.collection('users').document(user.uid).set({
                'email': email,
                'password': password,
                'rol': 'user',
                'fecha_creacion': firestore.SERVER_TIMESTAMP
            })
            return Response({'message': 'Usuario registrado con éxito'}, status=status.HTTP_201_CREATED)
        
        except Exception as e:
            return Response({'error': f'Error al registrar el usuario: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

class LoginAPIView(APIView):
    """
    Endpoint publico para login de un User
    """

    # El guarda no requiere el JWT para acceder
    # No se requiere autenticacion para acceder a este endpoint
    authentication_classes = []
    permission_classes = []

    def post(self, request):
        """
        Login de un User
        """

        email = request.data.get('email')
        password = request.data.get('password')
        api_key = os.getenv('FIREBASE_API_KEY')

        if not email or not password:
            return Response({'error': 'Faltan datos requeridos'}, status=status.HTTP_400_BAD_REQUEST)
        
        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key={api_key}"
        payload = {
            'email': email,
            'password': password,
            'returnSecureToken': True
        }
        try: 
            response = requests.post(url, data=payload)
            data = response.json()
            if response.status_code == 200:
                return Response({'message': 'Usuario logueado con éxito', 'token': data['idToken'], 'uid': data['localId']}, status=status.HTTP_200_OK)
            else:
                error_msg = data.get('error', {}).get('message', 'Error desconocido')
                return Response({'error': error_msg}, status=status.HTTP_401_UNAUTHORIZED)
        except Exception as e:
            return Response({'error': f'Error al loguear el usuario: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
