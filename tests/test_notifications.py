"""
tests/test_notifications.py
"""
from django.test import TestCase
from accounts.models import User
from notifications.models import Notification
from payments.services import NotificationService


class TestNotifications(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            email="n@t.com", full_name="N", role=User.Role.COMPANY, password="x"
        )

    def test_notification_created(self):
        NotificationService.send(
            recipient=self.user,
            notification_type="system",
            title="Teste",
            message="Mensagem de teste",
        )
        self.assertEqual(Notification.objects.filter(recipient=self.user).count(), 1)

    def test_mark_as_read(self):
        n = Notification.objects.create(
            recipient=self.user,
            notification_type="system",
            title="T",
            message="M",
            is_read=False,
        )
        n.mark_as_read()
        n.refresh_from_db()
        self.assertTrue(n.is_read)

    def test_unread_count(self):
        for i in range(3):
            Notification.objects.create(
                recipient=self.user, notification_type="system",
                title=f"N{i}", message="M", is_read=False
            )
        count = Notification.objects.filter(recipient=self.user, is_read=False).count()
        self.assertEqual(count, 3)
