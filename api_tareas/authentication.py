from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed
from api_tareas.firebase_config import getFirestore_client
from firebase_admin import auth

db = getFirestore_client()

class FirebaseAuthentication(BaseAuthentication):
    # Leer el JWT del encabezado de la solicitud y verificarlo, extraer el UID del token
    def authenticate(self, request):
        #Extraer el Token de la solicitud
        auth_header = request.META.get('HTTP_AUTHORIZATION') or request.headers.get('Authorization')
        if not auth_header:
            #No hubo token en la solicitud
            raise AuthenticationFailed('No se ha proporcionado un token de autenticación')
        partes = auth_header.split('Bearer ')
        if len(partes) != 2:
            #El token no tiene la forma Bearer <token>[
            raise AuthenticationFailed(f'Token de autenticación inválido {str(partes)}')
        id_token = partes[1]    

        try:
            #Firebase valida la firma del token
            decoded_token = auth.verify_id_token(id_token)
            uid = decoded_token['uid']
            email = decoded_token.get('email')
            
            user_profile=db.collection('users').document(uid).get()
            rol = user_profile.to_dict().get('rol','aprendiz') if user_profile.exists else 'aprendiz'
            print(f"El rol es {user_profile.to_dict().get('rol','aprendiz')}")

            #Creamos un usuario autenticado con el UID extraido del token
            class FirebaseUser:
                is_authenticated = True
                def __init__(self,uid,rol,email):
                    self.uid = uid  
                    self.rol = rol
                    self.email = email
                    self.is_authenticated = True
            return (FirebaseUser(uid,rol, email), decoded_token)
    
        except Exception as e:
            raise AuthenticationFailed(f'Error al autenticar con Firebase: {str(e)}')