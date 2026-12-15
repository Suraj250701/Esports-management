from rest_framework import serializers
from .models import tour
from Signup.models import Signup
from django.contrib.auth.models import User

class TourSerializer(serializers.ModelSerializer):
    class Meta:
        model = tour
        fields = '__all__'

class PlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Signup
        fields = ["userid", "username","email", "age", "country", "contact_number", "townhall",]

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    class Meta:
        model = User
        fields = [
            'username',
            # 'email',
            'password'
        ]
    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            # email=validated_data['email'],
            password=validated_data['password']
        )
        return user

