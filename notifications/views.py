from django.shortcuts import render
import os

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from notifications.models import PushSubscription
from .serializers import NotificationTemplateSerializer


from django.contrib.auth import get_user_model
from rest_framework.decorators import action

from rest_framework import status

from notifications.models import (
    NotificationTemplate,
    NotificationLog,
    
)


from .serializers import (
    NotificationTriggerSerializer,
    NotificationTemplateSerializer,
    NotificationLogSerializer,
)
from notifications.services.whatsapp_service import send_whatsapp_template
from notifications.services.email_service import send_email
from notifications.services.push_service import send_push_notification
from notifications.services.notification_service import NotificationService


# Create your views here.


from rest_framework import viewsets
from rest_framework.permissions import IsAdminUser

from .models import NotificationTrigger
from .serializers import NotificationTriggerSerializer


class NotificationTriggerViewSet(viewsets.ModelViewSet):

    queryset = NotificationTrigger.objects.all()

    serializer_class = NotificationTriggerSerializer

    permission_classes = [IsAdminUser]


from .models import NotificationTemplate
from .serializers import NotificationTemplateSerializer


class NotificationTemplateViewSet(viewsets.ModelViewSet):

    queryset = NotificationTemplate.objects.select_related(
        'trigger'
    ).all()

    serializer_class = NotificationTemplateSerializer

    permission_classes = [IsAdminUser]
    
    
    
    @action(detail=True, methods=["post"], url_path="test-send")
    def test_send(self, request, pk=None):

        template = self.get_object()

        user_id = request.data.get("user_id")

        if not user_id:
            return Response(
                {"error": "user_id is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        User = get_user_model()

        try:
            user = User.objects.get(id=user_id)
            content = NotificationService.get_rendered_content(template, user)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        results = []

        if template.channel == "whatsapp":

            phone = (
                getattr(user, "phone_number", "")
                or getattr(user, "phone", "")
            )

            if not phone:
                profile = getattr(user, "profile", None)
                if profile:
                    phone = profile.phone_number

            recipient = phone or ""

            if not recipient:
                return Response(
                    {"error": "User phone number not found"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                response = send_whatsapp_template(
                    to=recipient,
                    template_name=template.provider_template_name or "hello_world"
                )

                results.append({
                    "channel": "whatsapp",
                    "status": "sent",
                    "response": response
                })

            except Exception as error:
                results.append({
                    "channel": "whatsapp",
                    "status": "failed",
                    "error": str(error)
                })

        elif template.channel == "email":

            recipient = user.email

            if not recipient:
                return Response(
                    {"error": "User email not found"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                response = send_email(
                    to_email=recipient,
                    subject=content["subject"] or content["title"] or "Test Notification",
                    body=content["body"]

                )

                results.append({
                    "channel": "email",
                    "status": "sent",
                    "response": response
                })

            except Exception as error:
                results.append({
                    "channel": "email",
                    "status": "failed",
                    "error": str(error)
                })

        elif template.channel == "web_push":

            subscriptions = PushSubscription.objects.filter(
                user=user,
                is_active=True
            )

            if not subscriptions.exists():
                return Response(
                    {"error": "No active Web Push subscription found"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            for subscription in subscriptions:
                try:
                    response = send_push_notification(
                        subscription_id=subscription.subscription_id,
                        title=content["title"] or "Test Notification",
                        message=content["body"]

                    )

                    results.append({
                        "channel": "web_push",
                        "status": "sent",
                        "response": response
                    })

                except Exception as error:
                    results.append({
                        "channel": "web_push",
                        "status": "failed",
                        "error": str(error)
                    })

        else:
            return Response(
                {"error": "Unsupported notification channel"},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(
            {
                "message": "Test notification processed",
                "template_id": template.id,
                "channel": template.channel,
                "results": results
            },
            status=status.HTTP_200_OK
        )


    
    

def push_test_page(request):
    return render(
        request,
        "notifications/push_test.html",
        {
            "onesignal_app_id": os.getenv("ONESIGNAL_APP_ID")
        }
    )



@api_view(["POST"])
@permission_classes([IsAuthenticated])
def save_push_subscription(request):

    subscription_id = request.data.get("subscription_id")

    if not subscription_id:
        return Response(
            {"error": "Subscription ID is required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    subscription, created = PushSubscription.objects.update_or_create(
        subscription_id=subscription_id,
        defaults={
            "user": request.user,
            "is_active": True
        }
    )

    return Response({
        "message": "Push subscription saved successfully",
        "subscription_id": subscription.subscription_id,
        "user": request.user.username,
        "created": created
    })

class NotificationLogViewSet(viewsets.ReadOnlyModelViewSet):

    queryset = NotificationLog.objects.select_related(
        "user",
        "trigger"
    ).order_by("-created_at")

    serializer_class = NotificationLogSerializer

    permission_classes = [IsAdminUser]