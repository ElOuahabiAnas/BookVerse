from math import frexp

from django.contrib.auth import get_user_model
from djoser.serializers import UserCreateSerializer, UserSerializer

# ActivationEmail

User = get_user_model()

class CustomUserCreateSerializer(UserCreateSerializer):
    class Meta(UserCreateSerializer.Meta):
        model = User
        fields =  ('id', 'username', 'email', 'first_name', 'last_name',
                  'date_joined', 'is_active', 'is_staff', 'is_superuser' )
        # fields = '__all__'
        # extra_kwargs = {
        #     'password': {
        #         'write_only': True,
        #     }
        # }

class CustomUserSerializer(UserSerializer):
    class Meta(UserSerializer.Meta):
        model = User
        fields = '__all__'
        extra_kwargs = {
            'password': {
                'write_only': True,
            }
        }
