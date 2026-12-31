# Copyright (c) 2017 LINE Corporation
# These sources are released under the terms of the MIT license: see LICENSE

from unittest import mock

from django.db import transaction
from django.db.models.deletion import ProtectedError
from guardian.shortcuts import assign_perm, remove_perm

from promgen import models, signals, tests
from promgen.notification.user import NotificationUser


class SignalTest(tests.PromgenTest):
    def setUp(self):
        self.user = self.force_login(username="demo")

    def test_signals_dispatch_to_each_server_queue(self):
        models.Prometheus.objects.create(shard_id=1, host="server", port=9090)
        models.Prometheus.objects.create(shard_id=2, host="server", port=9091)
        for signal, task in (
            (signals.trigger_write_rules, "write_rules"),
            (signals.trigger_write_urls, "write_urls"),
        ):
            with self.subTest(task=task), mock.patch(f"promgen.tasks.{task}.apply_async") as send:
                signal.send(self)
                signal.send(self, force=True)
                self.assertCountEqual(
                    send.call_args_list,
                    [mock.call(queue="server:9090"), mock.call(queue="server:9091")],
                )

    @mock.patch("promgen.models.Audit.log")
    @mock.patch("promgen.signals.trigger_write_config.send")
    def test_write_signal(self, write_mock, log_mock):
        # Create a new project or testing
        project = models.Project.objects.create(
            name="Project", service_id=1, shard_id=1, owner=self.user
        )

        # Create a test farm
        farm = models.Farm.objects.create(name="farm", project=project)
        host = models.Host.objects.create(name="Host", farm=farm)

        e1 = models.Exporter.objects.create(
            job="Exporter 1",
            port=1234,
            project=project,
        )

        e2 = models.Exporter.objects.create(
            job="Exporter 2",
            port=1234,
            project=project,
        )

        self.assertEqual(
            write_mock.call_args_list,
            [mock.call(project), mock.call(farm), mock.call(host), mock.call(e1), mock.call(e2)],
        )

    @mock.patch("promgen.models.Audit.log")
    @mock.patch("promgen.signals.trigger_write_config.send")
    def test_write_and_delete(self, write_mock, log_mock):
        project = models.Project.objects.create(
            name="Project", service_id=1, shard_id=1, owner=self.user
        )

        # Create a test farm
        farm = models.Farm.objects.create(name="farm", project=project)
        host = models.Host.objects.create(name="Host", farm=farm)

        self.assertEqual(
            write_mock.call_args_list, [mock.call(project), mock.call(farm), mock.call(host)]
        )

        first_exporter = models.Exporter.objects.create(
            job="Exporter 1",
            port=1234,
            project=project,
        )
        self.assertEqual(write_mock.call_args_list[-1], mock.call(first_exporter))

        farm.delete()
        # For our test case, we refresh our copy from the DB to reflect the
        # deleted farm.
        project.refresh_from_db()

        deleted_host = write_mock.call_args_list[-2].args[0]
        self.assertIsInstance(deleted_host, models.Host)
        self.assertEqual(deleted_host.name, host.name)
        self.assertEqual(write_mock.call_args_list[-1], mock.call(farm))

        second_exporter = models.Exporter.objects.create(
            job="Exporter 2",
            port=1234,
            project=project,
        )
        self.assertEqual(write_mock.call_count, 7)
        self.assertEqual(write_mock.call_args_list[-1], mock.call(second_exporter))

    @mock.patch("promgen.models.Audit.log")
    def test_check_permissions_and_unsubscribe_notification(self, log_mock):
        service = models.Service.objects.get(pk=1)
        project = service.project_set.first()
        assign_perm("project_viewer", self.user, project)
        group = models.Group.objects.get(pk=1)
        group.user_set.add(self.user)

        NotificationUser.create(obj=project, value=str(self.user.pk), owner=self.user)

        # User has both user and group-project permission, removing user permission should
        # keep the subscription on project
        assign_perm("project_viewer", group, project)
        remove_perm("project_viewer", self.user, project)
        self.assertEqual(
            models.Sender.objects.filter(
                obj=project, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            1,
            "User should remain subscribed because they still have group permission",
        )

        # User has both group-project and service permission, removing group permission should
        # keep the subscription on project
        assign_perm("service_viewer", self.user, service)
        remove_perm("project_viewer", group, project)
        self.assertEqual(
            models.Sender.objects.filter(
                obj=project, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            1,
            "User should remain subscribed because they still have service permission",
        )

        # User only has user permission, removing service permission should
        # remove the subscription on project
        remove_perm("service_viewer", self.user, service)
        self.assertEqual(
            models.Sender.objects.filter(
                obj=project, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            0,
            "User should be unsubscribed because they no longer have any permissions",
        )

    @mock.patch("promgen.models.Audit.log")
    def test_unsubscribe_when_removing_permission(self, log_mock):
        service = models.Service.objects.get(pk=1)
        project = service.project_set.first()
        group = models.Group.objects.get(pk=1)
        group.user_set.add(self.user)

        # 1. Check if removing user permission unsubscribes user
        assign_perm("service_viewer", self.user, service)
        NotificationUser.create(obj=service, value=str(self.user.pk), owner=self.user)
        NotificationUser.create(obj=project, value=str(self.user.pk), owner=self.user)
        remove_perm("service_viewer", self.user, service)

        self.assertEqual(
            models.Sender.objects.filter(
                obj=service, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            0,
            "User should be unsubscribed service when permissions are removed",
        )

        self.assertEqual(
            models.Sender.objects.filter(
                obj=project, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            0,
            "User should be unsubscribed project too, because they only had permission on service",
        )

        # 2. Check if removing group permission unsubscribes user
        assign_perm("service_viewer", group, service)
        # Re-subscribe
        NotificationUser.create(obj=service, value=str(self.user.pk), owner=self.user)
        remove_perm("service_viewer", group, service)

        self.assertEqual(
            models.Sender.objects.filter(
                obj=service, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            0,
            "User should be unsubscribed service when permissions are removed",
        )

    @mock.patch("promgen.models.Audit.log")
    def test_unsubscribe_when_removing_user_from_group(self, log_mock):
        service = models.Service.objects.get(pk=1)
        group = models.Group.objects.get(pk=1)

        group.user_set.add(self.user)
        assign_perm("service_viewer", group, service)
        NotificationUser.create(obj=service, value=str(self.user.pk), owner=self.user)
        group.user_set.remove(self.user)

        self.assertEqual(
            models.Sender.objects.filter(
                obj=service, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            0,
            "User should be unsubscribed service when user is removed from group",
        )

    @mock.patch("promgen.models.Audit.log")
    def test_unsubscribe_when_project_change_service(self, log_mock):
        service = models.Service.objects.get(pk=1)
        other_service = models.Service.objects.get(pk=2)
        project = service.project_set.first()

        # Check if changing project service unsubscribes user
        # if they don't have permission on the new service
        NotificationUser.create(obj=project, value=str(self.user.pk), owner=self.user)
        project.service = other_service
        project.save()

        self.assertEqual(
            models.Sender.objects.filter(
                obj=project, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            0,
            "User should be unsubscribed from project when project changes service"
            " because they don't have permission on the new service",
        )

        # Check if changing project service keeps user subscribed
        # if they have permission on the new service
        assign_perm("service_viewer", self.user, service)
        # Re-subscribe
        NotificationUser.create(obj=project, value=str(self.user.pk), owner=self.user)
        project.service = service
        project.save()

        self.assertEqual(
            models.Sender.objects.filter(
                obj=project, sender="promgen.notification.user", value=str(self.user.pk)
            ).count(),
            1,
            "User should remain subscribed from project when project changes service"
            " because they have permission on the new service",
        )


class BatchWriteConfigTest(tests.PromgenTest):
    def setUp(self):
        models.Project.objects.filter(pk=2).update(service_id=1, shard_id=2)
        models.Prometheus.objects.create(shard_id=1, host="server", port=9090)
        models.Prometheus.objects.create(shard_id=2, host="server", port=9091)
        queue_patch = mock.patch("promgen.tasks.write_config.apply_async")
        sanitize_patch = mock.patch("promgen.tasks.sanitize_config")
        self.queue = queue_patch.start()
        self.sanitize = sanitize_patch.start()
        self.addCleanup(queue_patch.stop)
        self.addCleanup(sanitize_patch.stop)

    def assert_batch(self, projects, full=False):
        batch = signals._config_batch.get()
        self.assertIsNotNone(batch)
        self.assertEqual(dict(batch["projects"]), projects)
        self.assertEqual(batch["full"], full)

    def test_batch_deduplicates_projects_and_routes_by_server(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.Host.objects.get(pk=1).save()
                models.Exporter.objects.get(pk=1).save()
                models.Service.objects.get(pk=1).save()
            self.assert_batch({1: {1}, 2: {2}})
            self.queue.assert_not_called()

        self.assertIsNone(signals._config_batch.get())
        self.assertCountEqual(
            self.queue.call_args_list,
            [
                mock.call(
                    queue="server:9090", kwargs={"project_ids": [1], "server": "server:9090"}
                ),
                mock.call(
                    queue="server:9091", kwargs={"project_ids": [2], "server": "server:9091"}
                ),
            ],
        )
        self.sanitize.assert_not_called()

    def test_model_saves_record_affected_projects(self):
        cases = (
            # instance, dict of {shard_id: set of project_ids}
            (models.Host.objects.get(pk=1), {1: {1}}),
            (models.Farm.objects.get(pk=2), {2: {2}}),
            (models.Exporter.objects.get(pk=2), {2: {2}}),
            (models.Project.objects.get(pk=1), {1: {1}}),
            (models.Service.objects.get(pk=1), {1: {1}, 2: {2}}),
            (models.Shard.objects.get(pk=1), {1: {1}}),
            (models.CustomLabel.objects.get(pk=1), {1: {1}, 2: {2}}),
            (models.CustomLabelInstance.objects.get(pk=1), {1: {1}, 2: {2}}),
        )
        for instance, expected in cases:
            with self.subTest(model=type(instance).__name__):
                self.queue.reset_mock()
                with signals.batch_write_config():
                    with self.captureOnCommitCallbacks(execute=True):
                        instance.save()
                    self.assert_batch(expected)
                    self.queue.assert_not_called()
                self.assertEqual(self.queue.call_count, len(expected))

    def test_batch_combines_projects_for_all_servers_in_a_shard(self):
        project = models.Project.objects.create(
            name="third-project", service_id=1, shard_id=1, owner_id=1
        )
        models.Prometheus.objects.create(shard_id=1, host="replica", port=9090)
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.Service.objects.get(pk=1).save()
            self.assert_batch({1: {1, project.pk}, 2: {2}})
        self.assertCountEqual(
            self.queue.call_args_list,
            [
                mock.call(
                    queue="server:9090",
                    kwargs={"project_ids": [1, project.pk], "server": "server:9090"},
                ),
                mock.call(
                    queue="replica:9090",
                    kwargs={"project_ids": [1, project.pk], "server": "replica:9090"},
                ),
                mock.call(
                    queue="server:9091", kwargs={"project_ids": [2], "server": "server:9091"}
                ),
            ],
        )

    def test_project_move_records_old_and_new_shards(self):
        project = models.Project.objects.get(pk=1)
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                project.shard_id = 2
                project.save()
            self.assert_batch({1: {1}, 2: {1}})
        self.assertCountEqual(
            self.queue.call_args_list,
            [
                mock.call(
                    queue="server:9090", kwargs={"project_ids": [1], "server": "server:9090"}
                ),
                mock.call(
                    queue="server:9091", kwargs={"project_ids": [1], "server": "server:9091"}
                ),
            ],
        )

    def test_deletions_record_project_ids_before_cascade(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.Host.objects.get(pk=1).delete()
                models.Project.objects.get(pk=2).delete()
            self.assert_batch({1: {1}, 2: {2}})
        self.assertFalse(models.Project.objects.filter(pk=2).exists())
        self.assertCountEqual(
            self.queue.call_args_list,
            [
                mock.call(
                    queue="server:9090", kwargs={"project_ids": [1], "server": "server:9090"}
                ),
                mock.call(
                    queue="server:9091", kwargs={"project_ids": [2], "server": "server:9091"}
                ),
            ],
        )

    def test_label_deletion_records_all_affected_projects(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.CustomLabel.objects.get(pk=1).delete()
            self.assert_batch({1: {1}, 2: {2}})
        self.assertEqual(self.queue.call_count, 2)

    def test_deleting_exporter_and_farm_records_their_projects(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.Exporter.objects.get(pk=2).delete()
                models.Farm.objects.get(pk=1).delete()
            self.assert_batch({1: {1}, 2: {2}})
        self.assertEqual(self.queue.call_count, 2)

    def test_deleting_service_records_projects_before_cascade(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.Service.objects.get(pk=1).delete()
            self.assert_batch({1: {1}, 2: {2}})
        self.assertEqual(self.queue.call_count, 2)

    def test_deleting_shard_with_projects_is_protected(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                with self.assertRaises(ProtectedError):
                    models.Shard.objects.get(pk=1).delete()
            self.assert_batch({})
        self.queue.assert_not_called()

    def test_nested_batches_share_and_flush_the_same_projects(self):
        with signals.batch_write_config():
            outer = signals._config_batch.get()
            with self.captureOnCommitCallbacks(execute=True):
                models.Host.objects.get(pk=1).save()
            with signals.batch_write_config():
                self.assertIs(signals._config_batch.get(), outer)
                with self.captureOnCommitCallbacks(execute=True):
                    models.Exporter.objects.get(pk=2).save()
                self.assert_batch({1: {1}, 2: {2}})
            self.queue.assert_not_called()
        self.assertEqual(self.queue.call_count, 2)
        self.assertIsNone(signals._config_batch.get())

    def test_batch_waits_for_outer_transaction_commit(self):
        with self.captureOnCommitCallbacks(execute=True):
            with transaction.atomic():
                with signals.batch_write_config():
                    models.Host.objects.get(pk=1).save()
                    self.assert_batch({})
                self.queue.assert_not_called()
            self.queue.assert_not_called()
        self.queue.assert_called_once_with(
            queue="server:9090", kwargs={"project_ids": [1], "server": "server:9090"}
        )

    def test_rollback_does_not_add_projects_to_batch(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.Host.objects.get(pk=1).save()
                with transaction.atomic():
                    models.Exporter.objects.get(pk=2).save()
                    transaction.set_rollback(True)
            self.assert_batch({1: {1}})
        self.queue.assert_called_once_with(
            queue="server:9090", kwargs={"project_ids": [1], "server": "server:9090"}
        )

    def test_outer_transaction_rollback_does_not_queue(self):
        with self.captureOnCommitCallbacks(execute=True):
            with transaction.atomic():
                with signals.batch_write_config():
                    models.Host.objects.get(pk=1).save()
                    self.assert_batch({})
                transaction.set_rollback(True)
        self.queue.assert_not_called()
        self.sanitize.assert_not_called()

    def test_full_reconciliation_supersedes_queued_projects(self):
        with signals.batch_write_config():
            with self.captureOnCommitCallbacks(execute=True):
                models.Host.objects.get(pk=1).save()
                signals.trigger_write_config.send(self)
            self.assert_batch({1: {1}}, full=True)
        self.sanitize.assert_called_once_with()
        self.queue.assert_not_called()

    def test_unbatched_and_unaffected_changes_do_not_queue(self):
        models.Host.objects.get(pk=1).save()
        with signals.batch_write_config():
            models.Service.objects.get(pk=2).save()
            self.assert_batch({})
        self.queue.assert_not_called()
        self.sanitize.assert_not_called()
