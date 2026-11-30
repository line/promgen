# Copyright (c) 2017 LINE Corporation
# These sources are released under the terms of the MIT license: see LICENSE

import logging
from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.models import Group
from django.contrib.contenttypes.models import ContentType
from django.core.cache import cache
from django.db.models import Q
from django.db.models.signals import m2m_changed, post_delete, post_save, pre_delete, pre_save
from django.dispatch import Signal, receiver
from guardian.models import GroupObjectPermission, UserObjectPermission
from guardian.shortcuts import assign_perm, get_perms, remove_perm

from promgen import models, prometheus, tasks

logger = logging.getLogger(__name__)

trigger_write_config = Signal()
trigger_write_rules = Signal()
trigger_write_urls = Signal()
post_reload = Signal()


def multi_receiver(signal, senders, **kwargs):
    def _decorator(func):
        for sender in senders:
            signal.connect(func, sender=sender, **kwargs)
        return func

    return _decorator


def run_once(signal):
    """
    Run a signal only once

    Certain actions we want to run only once, at the end of
    processing so we wrap our function in a special decorator
    that uses Django's caching system to set whether we
    want to run it or not, and trigger the actual run with
    a force keyword at the end of the request when we run to run it
    """

    def _decorator(func):
        @wraps(func)
        def _wrapper(*args, **kwargs):
            key = f"{func.__module__}.{func.__name__}"
            if "force" in kwargs:
                logger.debug("Checking %s for %s", key, kwargs["sender"])
                kwargs.pop("force")
                if cache.get(key):
                    cache.delete(key)
                    logger.debug("Running %s for %s", key, kwargs["sender"])
                    return func(*args, **kwargs)
            else:
                logger.debug("Queueing %s for %s", key, kwargs["sender"])
                cache.set(key, 1)

        signal.connect(_wrapper)
        return _wrapper

    return _decorator


def skip_raw(func):
    """
    For many of our signals that call out to an external service, we want to skip
    it any time we have a raw object from a fixture. This decorator helps us centralize
    our check code to keep it consistent
    """

    @wraps(func)
    def _wrapper(*, raw=False, instance, **kwargs):
        if raw:
            logger.debug("Skipping %s:%s for raw %s", __name__, func.__name__, instance)
            return
        logger.debug("Running %s:%s for %s", __name__, func.__name__, instance)
        return func(raw=raw, instance=instance, **kwargs)

    return _wrapper


@run_once(trigger_write_config)
def _trigger_write_config(signal, **kwargs):
    targets = [server.host for server in models.Prometheus.objects.all()]
    for target in targets:
        logger.info("Queueing write_config on %s", target)
        tasks.write_config.apply_async(queue=target)
    if "request" in kwargs:
        messages.info(kwargs["request"], f"Updating config on {targets}")
    return True


@run_once(trigger_write_rules)
def _trigger_write_rules(signal, **kwargs):
    targets = [server.host for server in models.Prometheus.objects.all()]
    for target in targets:
        logger.info("Queueing write_rules on %s", target)
        tasks.write_rules.apply_async(queue=target)
    if "request" in kwargs:
        messages.info(kwargs["request"], f"Updating rules on {targets}")
    return True


@run_once(trigger_write_urls)
def _trigger_write_urls(signal, **kwargs):
    targets = [server.host for server in models.Prometheus.objects.all()]
    for target in targets:
        logger.info("Queueing write_urls on %s", target)
        tasks.write_urls.apply_async(queue=target)
    if "request" in kwargs:
        messages.info(kwargs["request"], f"Updating urls on {targets}")
    return True


@skip_raw
def update_log(sender, instance, **kwargs):
    # For our update_log, we hook the pre_save signal and make sure it's an
    # existing object by checking for a primary key. We then use that to get a
    # copy of the existing object from the database so that we can show the
    # changes
    if instance.pk:
        old = sender.objects.get(pk=instance.pk)
        models.Audit.log(f"Updated {sender.__name__} {instance}", instance, old)


pre_save.connect(update_log, sender=models.Exporter)
pre_save.connect(update_log, sender=models.Farm)
pre_save.connect(update_log, sender=models.Host)
pre_save.connect(update_log, sender=models.Project)
pre_save.connect(update_log, sender=models.Rule)
pre_save.connect(update_log, sender=models.Sender)
pre_save.connect(update_log, sender=models.Service)
pre_save.connect(update_log, sender=models.URL)
pre_save.connect(update_log, sender=models.Group)
pre_save.connect(update_log, sender=models.CustomLabelInstance)


@skip_raw
def create_log(sender, instance, created, **kwargs):
    # For our create_log, we have to hook post_save to make sure we have a
    # primary key set so that we can link back to it using the ContentType
    # system.
    if created:
        models.Audit.log(f"Created {sender.__name__} {instance}", instance)


post_save.connect(create_log, sender=models.Exporter)
post_save.connect(create_log, sender=models.Farm)
post_save.connect(create_log, sender=models.Host)
post_save.connect(create_log, sender=models.Project)
post_save.connect(create_log, sender=models.Rule)
post_save.connect(create_log, sender=models.Sender)
post_save.connect(create_log, sender=models.Service)
post_save.connect(create_log, sender=models.URL)
post_save.connect(create_log, sender=UserObjectPermission)
post_save.connect(create_log, sender=GroupObjectPermission)
post_save.connect(create_log, sender=models.Group)
post_save.connect(create_log, sender=models.CustomLabelInstance)


def delete_log(sender, instance, **kwargs):
    models.Audit.log(f"Deleted {sender.__name__} {instance}", instance)


post_delete.connect(delete_log, sender=models.Exporter)
post_delete.connect(delete_log, sender=models.Farm)
post_delete.connect(delete_log, sender=models.Host)
post_delete.connect(delete_log, sender=models.Project)
post_delete.connect(delete_log, sender=models.Rule)
post_delete.connect(delete_log, sender=models.Sender)
post_delete.connect(delete_log, sender=models.Service)
post_delete.connect(delete_log, sender=models.URL)
post_delete.connect(delete_log, sender=UserObjectPermission)
post_delete.connect(delete_log, sender=GroupObjectPermission)
post_delete.connect(delete_log, sender=models.Group)
post_delete.connect(delete_log, sender=models.CustomLabelInstance)


@skip_raw
def store_old_instance(instance, **kwargs):
    if instance.pk:
        old = instance.__class__.objects.get(pk=instance.pk)
        instance._old_instance = old


pre_save.connect(store_old_instance, sender=models.Project)


@receiver(post_save, sender=models.Rule)
@skip_raw
def save_rule(sender, instance, **kwargs):
    prometheus.check_rules([instance])
    trigger_write_rules.send(instance)


@receiver(post_delete, sender=models.Rule)
def delete_rule(sender, instance, **kwargs):
    trigger_write_rules.send(instance)


@receiver(post_save, sender=models.URL)
@skip_raw
def save_url(sender, instance, **kwargs):
    trigger_write_urls.send(instance)


@receiver(post_delete, sender=models.URL)
def delete_url(sender, instance, **kwargs):
    trigger_write_urls.send(instance)


@receiver(post_save, sender=models.Host)
@skip_raw
def save_host(sender, instance, **kwargs):
    """Only trigger write if parent project also has exporters"""
    if instance.farm.project.exporter_set.exists():
        trigger_write_config.send(instance)


@receiver(pre_delete, sender=models.Host)
def delete_host(sender, instance, **kwargs):
    """Only trigger write if parent project also has exporters"""
    if instance.farm.project.exporter_set.exists():
        trigger_write_config.send(instance)


@receiver(pre_delete, sender=models.Farm)
def delete_farm(sender, instance, **kwargs):
    """Only trigger write if parent project also has exporters"""
    trigger_write_config.send(instance)


@receiver(post_save, sender=models.Exporter)
@skip_raw
def save_exporter(sender, instance, **kwargs):
    """Only trigger write if parent project also has hosts"""
    if hasattr(instance.project, "farm") and instance.project.farm.host_set.exists():
        trigger_write_config.send(instance)


@receiver(pre_delete, sender=models.Exporter)
def delete_exporter(sender, instance, **kwargs):
    """Only trigger write if parent project also has hosts"""
    if hasattr(instance.project, "farm") and instance.project.farm.host_set.exists():
        trigger_write_config.send(instance)


@receiver(post_save, sender=models.Project)
@skip_raw
def save_project(instance, **kwargs):
    if hasattr(instance, "_old_instance") and instance._old_instance.shard != instance.shard:
        if instance.rule_set.exists():
            trigger_write_rules.send(instance)
        if instance.url_set.exists():
            trigger_write_urls.send(instance)

    if (
        hasattr(instance, "farm")
        and instance.farm.host_set.exists()
        and instance.exporter_set.exists()
    ):
        trigger_write_config.send(instance)
        return True


@receiver(pre_delete, sender=models.Project)
def delete_project(sender, instance, **kwargs):
    if (
        hasattr(instance, "farm")
        and instance.farm.host_set.exists()
        and instance.exporter_set.exists()
    ):
        trigger_write_config.send(instance)


@receiver(post_save, sender=models.Service)
@skip_raw
def save_service(*, sender, instance, **kwargs):
    # We saving a service, we delegate the configuration reload triggering to
    # the child projects which have additional information about if we need to
    # write out our file or not. We call our save_project signal directly
    # (instead of through post_save.save) because we don't want to trigger other
    # attached signals
    # We don't use sender here, but put it in our parameters so we don't pass
    # two sender entries to save_project
    for project in instance.project_set.prefetch_related("farm", "farm__host_set", "exporter_set"):
        if save_project(sender=models.Project, instance=project, **kwargs):
            # If any of our save_project returns True, then we do not need to
            # check any others
            return True


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
@skip_raw
def add_email_sender(instance, created, **kwargs):
    if instance.email:
        models.Sender.objects.get_or_create(
            obj=instance, sender="promgen.notification.email", value=instance.email, owner=instance
        )
    else:
        logger.warning("No email for user %s", instance)


# Not a 'real' signal but we match most of the interface for post_save
def check_user_subscription(sender, instance, created, request):
    # When a user subscribes to a notification, we want to ensure
    # they have a default notification enabled
    if instance.sender != "promgen.notification.user":
        messages.success(request, "Subscription saved")
        return

    notifiers = models.Sender.objects.filter(obj=instance.owner)
    if notifiers:
        logger.debug("Existing notifiers found")
        return

    if instance.owner.email:
        models.Sender.objects.get_or_create(
            obj=instance.owner,
            sender="promgen.notification.email",
            value=instance.owner.email,
        )
        messages.success(request, "Subscribed using %s" % (instance.owner.email))
    else:
        messages.warning(request, "No email configured")


@receiver(post_save, sender=models.Service)
@skip_raw
def add_default_service_subscription(instance, created, **kwargs):
    if created and instance.owner:
        sender, new_notifier = models.Sender.objects.get_or_create(
            obj=instance,
            sender="promgen.notification.user",
            value=str(instance.owner.pk),
            defaults={"owner": instance.owner},
        )


@receiver(post_save, sender=models.Project)
@skip_raw
def add_default_project_subscription(instance, created, **kwargs):
    if created and instance.owner:
        sender, new_notifier = models.Sender.objects.get_or_create(
            obj=instance,
            sender="promgen.notification.user",
            value=str(instance.owner.pk),
            defaults={"owner": instance.owner},
        )


@skip_raw
def assign_admin_to_owner(sender, instance, created, **kwargs):
    # assign the admin role to the owner of the instance when it is created
    if created and instance.owner:
        assign_perm(sender._meta.model_name + "_admin", instance.owner, instance)


post_save.connect(assign_admin_to_owner, sender=models.Service)
post_save.connect(assign_admin_to_owner, sender=models.Project)


@skip_raw
def remove_obj_perms_connected_with_user(sender, instance, **kwargs):
    filters = Q(content_type=ContentType.objects.get_for_model(instance), object_pk=instance.pk)
    UserObjectPermission.objects.filter(filters).delete()
    GroupObjectPermission.objects.filter(filters).delete()


post_delete.connect(remove_obj_perms_connected_with_user, sender=models.Service)
post_delete.connect(remove_obj_perms_connected_with_user, sender=models.Project)
post_delete.connect(remove_obj_perms_connected_with_user, sender=models.Farm)
post_delete.connect(remove_obj_perms_connected_with_user, sender=models.Group)


def remove_other_existing_perms(sender, instance, **kwargs):
    if sender == UserObjectPermission:
        permissions = get_perms(instance.user, instance.content_object)
        for perm in permissions:
            if perm != instance.permission.codename:
                remove_perm(perm, instance.user, instance.content_object)
    elif sender == GroupObjectPermission:
        permissions = get_perms(instance.group, instance.content_object)
        for perm in permissions:
            if perm != instance.permission.codename:
                remove_perm(perm, instance.group, instance.content_object)


# User or Group should only have one permission for an object, so we remove all permissions
# except the one just added.
post_save.connect(remove_other_existing_perms, sender=UserObjectPermission)
post_save.connect(remove_other_existing_perms, sender=GroupObjectPermission)


def check_and_unsubscribe(user, object):
    # Only Service and Project can subscribe to notifications
    if not isinstance(object, (models.Service, models.Project)):
        return

    # To be cautious, we check if the user still has any permissions on the object or its parent
    if any(user.has_perm(perm[0], object) for perm in object.__class__._meta.permissions):
        return
    if isinstance(object, models.Project):
        if any(
            user.has_perm(perm[0], object.service)
            for perm in object.service.__class__._meta.permissions
        ):
            return

    models.Sender.objects.filter(
        sender="promgen.notification.user", value=str(user.pk), obj=object
    ).delete()

    # In case that user subscribed to Project while they only had permissions on Service,
    # we also unsubscribe them from the child Projects when removing permissions from Service.
    if isinstance(object, models.Service):
        for project in object.project_set.all():
            check_and_unsubscribe(user, project)


@skip_raw
def unsubscribe_when_removing_permission(sender, instance, **kwargs):
    if sender == UserObjectPermission:
        check_and_unsubscribe(instance.user, instance.content_object)

    elif sender == GroupObjectPermission:
        for user in instance.group.user_set.all():
            check_and_unsubscribe(user, instance.content_object)


post_delete.connect(unsubscribe_when_removing_permission, sender=UserObjectPermission)
post_delete.connect(unsubscribe_when_removing_permission, sender=GroupObjectPermission)


@receiver(m2m_changed, sender=Group.user_set.through)
def unsubscribe_when_user_removed_from_group(sender, instance, action, pk_set, **kwargs):
    if action == "post_remove":
        for user_pk in pk_set:
            user = instance.user_set.model.objects.get(pk=user_pk)
            for groupObjectPermission in GroupObjectPermission.objects.filter(group=instance):
                check_and_unsubscribe(user, groupObjectPermission.content_object)


@receiver(post_save, sender=models.Project)
def unsubscribe_when_project_change_service(sender, instance, created, **kwargs):
    if not created:
        for notifier in instance.notifiers.filter(sender="promgen.notification.user"):
            user = models.User.objects.get(pk=int(notifier.value))
            check_and_unsubscribe(user, instance)
