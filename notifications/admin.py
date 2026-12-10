
from django.contrib import admin
from .models import (
    NotificationTrigger,
    NotificationTemplate,
    PushSubscription,
    NotificationLog
)


class NotificationTemplateInline(admin.TabularInline):
    model = NotificationTemplate
    extra = 1


@admin.register(NotificationTrigger)
class NotificationTriggerAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'event_key',
        'is_active'
    )

    list_filter = ('is_active',)
    search_fields = ('name', 'event_key')
    list_editable = ('is_active',)

    inlines = [NotificationTemplateInline]


@admin.register(PushSubscription)
class PushSubscriptionAdmin(admin.ModelAdmin):
    list_display = (
        'user',
        'subscription_id',
        'is_active'
    )
    list_filter = ('is_active',)
    search_fields = ('subscription_id',)


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = (
        'trigger',
        'channel',
        'recipient',
        'status',
        'created_at'
    )
    list_filter = ('channel', 'status', 'created_at')
    search_fields = ('recipient', 'trigger__name')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
