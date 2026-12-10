from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import push_test_page, save_push_subscription
from .views import (
    NotificationTriggerViewSet,
    NotificationTemplateViewSet,
    NotificationLogViewSet,
)


from .views import (
    NotificationTriggerViewSet,
    NotificationTemplateViewSet
)
from .views import push_test_page

router = DefaultRouter()

router.register(
    'triggers',
    NotificationTriggerViewSet,
    basename='triggers'
)

router.register(
    'templates',
    NotificationTemplateViewSet,
    basename='templates'
)
router.register(
    "logs",
    NotificationLogViewSet,
    basename="logs"
)

urlpatterns = [
    path('', include(router.urls)),
    path("push-test/", push_test_page, name="push_test"),
    path(
    "api/push/subscribe/",
    save_push_subscription,
    name="save_push_subscription"
),

]