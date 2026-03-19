from google_crc32c import value
from rest_framework import serializers


class TareaSerializer(serializers.Serializer):
    """Validar datos entrantes JSON antes de enviarlos a FireStore"""

    titulo = serializers.CharField(max_length=100)
    descripcion = serializers.CharField()
    estado = serializers.CharField(default='Pendiente', max_length=20, required=False)

    def validate_titulo(self, value):
        if len(value) < 5:
            raise serializers.ValidationError("El título debe tener al menos 5 caracteres.")
        
        return value
    
    def validate_estado(self, value):
        if value not in ['Pendiente', 'Completada']:
            raise serializers.ValidationError("El estado debe ser 'Pendiente' o 'Completada'.")
        
        return value
    
    def validate_descripcion(self, value):
        if len(value) < 10:
            raise serializers.ValidationError("La descripción debe tener al menos 10 caracteres.")
        
        return value