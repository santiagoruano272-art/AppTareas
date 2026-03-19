from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from .serializars import TareaSerializer
from api_tareas.firebase_config import getFirestore_client
from firebase_admin import firestore
from api_tareas.authentication import FirebaseAuthentication

db = getFirestore_client()


class TareaAPIView(APIView):

    authentication_classes = [FirebaseAuthentication]
    permission_classes = [IsAuthenticated]

    """
    GET: Trae tareas según rol
    - instructor → todas
    - aprendiz → solo las suyas
    """
    def get(self, request, tarea_id=None):
        uid_user = request.user.uid
        rol_usuario = request.user.rol

        #Parametros de la consulta
        limit = int(request.query_params.get('limit',10) ) # el 10 es el limite por defecto 
        last_doc_id = request.query_params.get('last_doc_id')

        #Definir la consulta dependiendo del rol
        if rol_usuario == 'instructor':
            #No tiene ningun filtro
            query = db.collection('api_tareas')
            mensaje = "Listando como rol instructor"
        else:
            # Los aprendices solo van a ver los que tienen en su uid
            query = db.collection('api_tareas').where('usuario_id', '==', uid_user)
            mensaje= "Listando como aprendiz"

        #Ordenar
        # comento esta linea porque me sale error al filtrar las tareas ya que debe de haber alguna sin fecha de creacion y por eso me manda error 500query= query.order_by('fecha_creacion')

        #Logica de la paginacion 
        if last_doc_id:
            last_doc = db.collection('api_tareas').document(last_doc_id).get()
            if last_doc.exists:
                query = query.start_after(last_doc)  
        
        # Aplicar el limite

        docs = query.limit(limit).stream()

        tareas = []

        for doc in docs:
            tarea_data = doc.to_dict()
            tarea_data['id'] = doc.id
            tareas.append(tarea_data)
        return Response({
            "mensaje": mensaje,
            "total en paginas": len(tareas), # recorre y trae todas las tareas que hayan y las trae
            "datos":tareas, #Trae la coleccion con los valores que tiene cada tarea
            "next_page_token": tareas[-1]['id'] if tareas else None  
        },status=status.HTTP_200_OK)


    """
    POST: Crear tarea
    """
    def post(self, request):

        serializer = TareaSerializer(data=request.data)

        if serializer.is_valid():
            datos_validados = serializer.validated_data
            datos_validados['uid_user'] = request.user.uid
            datos_validados['fecha_creacion'] = firestore.SERVER_TIMESTAMP


            try:
                nuevo_doc = db.collection('api_tareas').add(datos_validados)
                id_generado = nuevo_doc[1].id

            # 🔥 Obtener documento ya guardado
                doc_guardado = db.collection('api_tareas').document(id_generado).get()
                tarea_final = doc_guardado.to_dict()
                tarea_final['id'] = id_generado

                return Response(
                    {
                        "mensaje": "Tarea creada con éxito",
                        "tarea": tarea_final
                    },
                    status=status.HTTP_201_CREATED
                )

            except Exception as e:
                return Response(
                    {'error': f'Error al crear la tarea: {str(e)}'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    """
    PUT: Actualizar tarea
    """
    def put(self, request, tarea_id=None):

        if not tarea_id:
            return Response(
                {'error': 'Falta el ID de la tarea'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            doc_ref = db.collection('api_tareas').document(tarea_id)
            doc = doc_ref.get()

            if not doc.exists:
                return Response(
                    {'error': 'Tarea no encontrada'},
                    status=status.HTTP_404_NOT_FOUND
                )

            tarea_data = doc.to_dict()

            # Permitir instructor o dueño
            if request.user.rol != 'instructor' and \
               tarea_data.get('uid_user') != request.user.uid:
                return Response(
                    {'error': 'No tienes permiso para actualizar esta tarea'},
                    status=status.HTTP_403_FORBIDDEN
                )

            serializer = TareaSerializer(
                data=request.data,
                partial=True
            )

            if serializer.is_valid():
                doc_ref.update(serializer.validated_data)

                return Response(
                    {
                        "mensaje": "Tarea actualizada con éxito",
                        "tarea": serializer.validated_data
                    },
                    status=status.HTTP_200_OK
                )

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response(
                {'error': f'Error al actualizar la tarea: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    """
    DELETE: Eliminar tarea
    """
    def delete(self, request, tarea_id=None):

        if not tarea_id:
            return Response(
                {'error': 'Falta el ID de la tarea'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            doc_ref = db.collection('api_tareas').document(tarea_id)
            doc = doc_ref.get()

            if not doc.exists:
                return Response(
                    {'error': 'Tarea no encontrada'},
                    status=status.HTTP_404_NOT_FOUND
                )

            tarea_data = doc.to_dict()
            uid_dueno = tarea_data.get('uid_user')
            uid_actual = request.user.uid
            rol_actual = request.user.rol

            # 🔐 REGLAS DE NEGOCIO

            # Si es instructor
            if rol_actual == 'instructor':
                if uid_dueno == uid_actual:
                    return Response(
                        {'error': 'El instructor no puede eliminar sus propias tareas'},
                        status=status.HTTP_403_FORBIDDEN
                    )

            # Si es aprendiz
            elif rol_actual == 'aprendiz':
                if uid_dueno != uid_actual:
                    return Response(
                        {'error': 'No tienes permiso para eliminar esta tarea'},
                        status=status.HTTP_403_FORBIDDEN
                    )

            # Si pasa las validaciones → eliminar
            doc_ref.delete()

            return Response(
                {"mensaje": "Tarea eliminada con éxito"},
                status=status.HTTP_200_OK
            )

        except Exception as e:
            return Response(
                {'error': f'Error al eliminar la tarea: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )