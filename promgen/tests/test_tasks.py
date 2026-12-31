# Copyright (c) 2017 LINE Corporation
# These sources are released under the terms of the MIT license: see LICENSE

import collections
from unittest import mock

from billiard.exceptions import SoftTimeLimitExceeded
from django.test import override_settings

from promgen import models, tasks, tests
from promgen.notification.webhook import NotificationWebhook


class ProcessAlertRetryTest(tests.PromgenTest):
    @override_settings(PROMGEN=tests.SETTINGS)
    @override_settings(CELERY_TASK_ALWAYS_EAGER=True)
    def test_retry_does_not_duplicate_notifications(self):
        # Only our Webhook sender should be triggered, with two distinct targets
        models.Sender.objects.exclude(sender=NotificationWebhook.__module__).update(enabled=False)
        NotificationWebhook.create(
            obj=models.Project.objects.get(pk=1), value="http://webhook.example.com/a", owner_id=1
        )
        NotificationWebhook.create(
            obj=models.Service.objects.get(pk=1), value="http://webhook.example.com/b", owner_id=1
        )
        alert = models.Alert.objects.create(body=tests.Data("examples", "alertmanager.json").raw())

        queued = collections.Counter()
        calls = []

        def delay(driver, target, data, alert_pk):
            # The soft time limit hits while queueing the second target, on the first run only
            calls.append(target)
            if len(calls) == 2:
                raise SoftTimeLimitExceeded()
            queued[target] += 1

        with (
            mock.patch("promgen.tasks.send_notification.delay", side_effect=delay),
            mock.patch("promgen.tasks.index_alert.delay") as index,
        ):
            tasks.process_alert.delay(alert.pk)

        self.assertEqual(
            dict(queued),
            {"http://webhook.example.com/a": 1, "http://webhook.example.com/b": 1},
            "Each target is notified exactly once, even after a retry",
        )
        self.assertEqual(index.call_count, 1, "Labels are indexed only once")
