from rest_framework import serializers
from .models import CustomUser

class UserSerializer(serializers.ModelSerializer):
    """Serializer representing user profiles for JSON APIs."""
    class Meta:
        model = CustomUser
        fields = ('id', 'username', 'email', 'phone_number', 'address', 'profile_picture', 'created_at')
        read_only_fields = ('id', 'username', 'created_at')
