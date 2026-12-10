from django.db import models

# Create your models here.


from django.db import models
from django.conf import settings


class NotificationTrigger(models.Model):

    name = models.CharField(max_length=100)

    event_key = models.SlugField(
        max_length=100,
        unique=True
    )

    description = models.TextField(
        blank=True,
        null=True
    )

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['id']

    def __str__(self):
        return self.name




class NotificationTemplate(models.Model):

    class Channel(models.TextChoices):
        WHATSAPP = 'whatsapp', 'WhatsApp'
        EMAIL = 'email', 'Email'
        WEB_PUSH = 'web_push', 'Web Push'

    trigger = models.ForeignKey(
        NotificationTrigger,
        on_delete=models.CASCADE,
        related_name='templates'
    )

    channel = models.CharField(
        max_length=20,
        choices=Channel.choices
    )

    subject = models.CharField(
        max_length=255,
        blank=True
    )

    title = models.CharField(
        max_length=255,
        blank=True
    )

    body = models.TextField()

    variable_mapping = models.JSONField(
        default=dict,
        blank=True
    )

    provider_template_name = models.CharField(
        max_length=255,
        blank=True
    )

    is_enabled = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['trigger', 'channel'],
                name='unique_trigger_channel'
            )
        ]

    def __str__(self):
        return f"{self.trigger.name} - {self.channel}"






class PushSubscription(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )

    subscription_id = models.CharField(
        max_length=500,
        unique=True
    )

    endpoint = models.TextField()

    p256dh = models.CharField(
    max_length=255,
    blank=True,
    default=''
)

    auth = models.CharField(
    max_length=255,
    blank=True,
    default=''
)

    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Push Subscription - {self.user}"





class NotificationLog(models.Model):

    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SENT = 'sent', 'Sent'
        FAILED = 'failed', 'Failed'

    trigger = models.ForeignKey(
        NotificationTrigger,
        on_delete=models.SET_NULL,
        null=True
    )

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    channel = models.CharField(
        max_length=20
    )

    recipient = models.CharField(
        max_length=255
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING
    )

    provider_response = models.JSONField(
        default=dict,
        blank=True
    )

    error_message = models.TextField(blank=True)

    sent_at = models.DateTimeField(
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.channel} - {self.status}"
