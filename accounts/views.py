from django.shortcuts import render

# Create your views here.

from django.contrib.auth import authenticate
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token

from notifications.services.notification_service import (
    NotificationService
)


class LoginAPIView(APIView):

    permission_classes = [AllowAny]

    def post(self, request):

        username = request.data.get('username')
        password = request.data.get('password')

        user = authenticate(
            username=username,
            password=password
        )

        if user is None:
            return Response(
                {'error': 'Invalid username or password'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token, created = Token.objects.get_or_create(
            user=user
        )

        logs = NotificationService.process_event(
            'login',
            user
        )

        return Response({
            'message': 'Login successful',
            'token': token.key,
            'username': user.username,
            'notifications_created': len(logs)
        })


class LogoutAPIView(APIView):

    permission_classes = [IsAuthenticated]

    def post(self, request):

        user = request.user

        logs = NotificationService.process_event(
            'logout',
            user
        )

        if request.auth:
            request.auth.delete()

        return Response({
            'message': 'Logout successful',
            'notifications_created': len(logs)
        })
