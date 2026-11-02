from rest_framework import serializers
from .models import tour
from Signup.models import Signup

class TourSerializer(serializers.ModelSerializer):
    class Meta:
        model = tour
        fields = '__all__'

class PlayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Signup
        fields = ["userid", "username","email", "age", "country", "contact_number", "townhall",]