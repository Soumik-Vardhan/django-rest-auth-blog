from django.contrib.auth.models import User
from rest_framework import serializers
import re

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only= True)

    class Meta:
        model = User
        fields = ["id","username","password"]

    def validate_password(self,password):
        username = self.initial_data.get("username")
        #checking full username
        if username.lower() in password.lower():
            raise serializers.ValidationError("Password should not contain your username")
        for i in range(len(username)-3):
            if username[i:i+4].lower() in password.lower():
                raise serializers.ValidationError("Password should not contain parts of your username") 
        if len(password)<8:
            raise serializers.ValidationError("Password must be at least 8 characters long")    
        #must contain at least one digit
        if not re.search(r"\d",password):
            raise serializers.ValidationError("Password must contain at least one digit")
        #contain a special character
        if not re.search(r"[!@#$%^&*(),.?\":{}|<>]",password):
            raise serializers.ValidationError("Password must contain at least one special character")
        return password
    def create(self,validated_data):
        user = User.objects.create_user(
            username = validated_data["username"],
            password = validated_data["password"]
        )
        return user

#         Takes JSON input

# Validates it

# Creates a user securely (password is hashed)