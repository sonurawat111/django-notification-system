
from django.utils import timezone

from notifications.models import (
    NotificationTrigger,
    NotificationTemplate,
    NotificationLog,
    PushSubscription
)

from notifications.services.push_service import (
    send_push_notification
)


from notifications.services.whatsapp_service import (
    send_whatsapp_template
)

from notifications.services.email_service import send_email

import re

from django.utils import timezone

from notifications.models import (
    NotificationTrigger,
    NotificationTemplate,
    NotificationLog,
    PushSubscription
)

from notifications.services.push_service import (
    send_push_notification
)


from notifications.services.whatsapp_service import (
    send_whatsapp_template
)

from notifications.services.email_service import send_email






class NotificationService:

    @staticmethod
    def get_recipient(user, channel):

        if channel == 'email':
            return user.email or ''

        if channel == 'whatsapp':
            phone = (
                getattr(user, 'phone_number', '')
                or getattr(user, 'phone', '')
            )

            if not phone:
                profile = getattr(user, 'profile', None)
                if profile:
                    phone = getattr(profile, 'phone_number', '')

            return phone or ''

        if channel == 'web_push':
            return 'browser_subscribers'

        return ''
        
    
    @staticmethod
    def render_template(text, user, variable_mapping=None):
        import re

        if not text:
            return ""

        context = {
            "username": user.get_username(),
            "first_name": getattr(user, "first_name", ""),
            "last_name": getattr(user, "last_name", ""),
            "email": getattr(user, "email", ""),
            "phone": NotificationService.get_recipient(
                user, "whatsapp"
            ),
        }

        if isinstance(variable_mapping, dict):
            for variable, user_field in variable_mapping.items():
                if not isinstance(user_field, str):
                    continue

                value = user

                for field in user_field.split("."):
                    value = getattr(value, field, "")

                context[variable.strip("{} ")] = value or ""

        def replace_variable(match):
            variable = match.group(1).strip()
            return str(context.get(variable, match.group(0)))

        return re.sub(
            r"\{\{\s*(.*?)\s*\}\}",
            replace_variable,
            str(text)
        )

    @staticmethod
    def get_rendered_content(template, user):
        mapping = template.variable_mapping or {}

        return {
            "body": NotificationService.render_template(
                template.body, user, mapping
            ),
            "subject": NotificationService.render_template(
                template.subject, user, mapping
            ),
            "title": NotificationService.render_template(
                template.title, user, mapping
            ),
        }



    


    
    @staticmethod
    def process_event(event_key, user):

        try:
            trigger = NotificationTrigger.objects.get(
                event_key=event_key,
                is_active=True
            )
        except NotificationTrigger.DoesNotExist:
            return []

        templates = NotificationTemplate.objects.filter(
            trigger=trigger,
            is_enabled=True
        )

        results = []

        for template in templates:

            # Dynamic template variables
            content = NotificationService.get_rendered_content(
                template, user
            )

            rendered_body = content["body"]
            rendered_subject = content["subject"]
            rendered_title = content["title"]

            if template.channel == 'web_push':

                subscriptions = PushSubscription.objects.filter(
                    user=user,
                    is_active=True
                )

                recipients = [
                    subscription.subscription_id
                    for subscription in subscriptions
                ]

            else:
                recipient = NotificationService.get_recipient(
                    user,
                    template.channel
                )

                recipients = [recipient] if recipient else []

            if not recipients:

                log = NotificationLog.objects.create(
                    trigger=trigger,
                    user=user,
                    channel=template.channel,
                    recipient='',
                    status='failed',
                    error_message='No valid recipient available'
                )

                results.append(log)
                continue

            for recipient in recipients:

                log = NotificationLog.objects.create(
                    trigger=trigger,
                    user=user,
                    channel=template.channel,
                    recipient=recipient,
                    status='pending',
                    provider_response={
                        'template_id': template.id,
                        'message': rendered_body,
                    }
                )

                try:

                    if template.channel == 'whatsapp':

                        template_name = (
                            template.provider_template_name
                            or 'hello_world'
                        )

                        response = send_whatsapp_template(
                            to=recipient,
                            template_name=template_name
                        )

                        log.status = 'sent'
                        log.provider_response = response
                        log.sent_at = timezone.now()

                    elif template.channel == 'email':

                        response = send_email(
                            to_email=recipient,
                            subject=rendered_subject or 'Notification',
                            body=rendered_body
                        )

                        log.status = 'sent'
                        log.provider_response = response
                        log.sent_at = timezone.now()

                    elif template.channel == 'web_push':

                        response = send_push_notification(
                            subscription_id=recipient,
                            title=rendered_title or 'Notification',
                            message=rendered_body
                        )

                        log.status = 'sent'
                        log.provider_response = response
                        log.sent_at = timezone.now()

                except Exception as error:

                    log.status = 'failed'
                    log.error_message = str(error)

                log.save()
                results.append(log)

        return results



