from django.shortcuts import render
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import api_view
from .serializers import RegisterSerializer
from django.contrib.auth import authenticate
from rest_framework.authtoken.models import Token
from django.utils import timezone
from .models import UserSecurity
from rest_framework import status
from django.contrib.auth.models import User
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
# Create your views here.
@api_view(["GET"])
def health_check(request):
    return Response({"status":"ok"},status=status.HTTP_200_OK)

@api_view(['POST'])
def register(request):
    serializer = RegisterSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        return Response(
            {
                "id":user.id,
                "username":user.username
            },
            status = status.HTTP_201_CREATED
        )
    return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)


MAX_ATTEMPTS = 5
@api_view(['POST'])
def login(request):
    username = request.data.get("username")
    password = request.data.get("password") 
    
    try:
        security = UserSecurity.objects.get(
            user__username=username
            )
    except UserSecurity.DoesNotExist:
        return Response({"error":"Invalid credentials"},status=status.HTTP_401_UNAUTHORIZED)
    if security.is_locked():
        return Response(
            {
                "error":"Account is temporarily locked. Try again later."
            },
            status=status.HTTP_403_FORBIDDEN
        )
    user = authenticate(username=username,password=password)
    if not user:
        security.failed_login_attempts += 1
        security.save()

        if security.failed_login_attempts >= MAX_ATTEMPTS:
            security.lock(15)
            return Response(
                {
                    "error":"Account locked due to multiple failed login attempts. Try again later."
                },
                status=status.HTTP_403_FORBIDDEN
            )
        return Response(
            {
                "error":"Invalid credentials"
                }
                ,status=status.HTTP_401_UNAUTHORIZED
                )
    security.reset()
    token, created= Token.objects.get_or_create(user=user)
    return Response(
        {
            "token":token.key
            },status=status.HTTP_200_OK
            )
    pass

@api_view(['POST'])
def request_password_reset(request):
    email = request.data.get("email")
    try:
        user = User.objects.get(email=email)
    except User.DoesNotExist:
        return Response({"message":"If the email is registered, a reset link will be sent."},status=status.HTTP_200_OK)
    token = PasswordResetTokenGenerator().make_token(user)
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    # Here, you would send an email containing the reset link with uid and token
    reset_link = f"http://example.com/reset-password/{uid}/{token}/"
    print(f"Password reset link for {email}: {reset_link}")

    return Response({"message":"If the email is registered, a reset link will be sent."},status=status.HTTP_200_OK)

@api_view(['POST'])
def confirm_password_reset(request):
    uid = request.data.get("uid")
    token = request.data.get("token")
    new_password = request.data.get("new_password")
    try:
        uid = urlsafe_base64_decode(uid).decode()
        user = User.objects.get(pk=uid)
    except Exception:
        return Response(
            {
                "error":"Invalid reset link."
            },status=status.HTTP_400_BAD_REQUEST
        )
    if not PasswordResetTokenGenerator().check_token(user,token):
        return Response(
            {
                "error":"Invalid or expired reset link."
            },status=status.HTTP_400_BAD_REQUEST
        )
    user.set_password(new_password)
    user.save()
    return Response(
        {
            "message":"Password has been reset successfully."
        },status=status.HTTP_200_OK
    )
    
# Accepts POST request

# Validates data

# Creates user

# Returns success or error