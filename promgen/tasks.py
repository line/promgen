# Copyright (c) 2017 LINE Corporation
# These sources are released under the terms of the MIT license: see LICENSE
import collections
import hashlib
import logging
import os
import re
import socket
from datetime import datetime

from atomicwrites import atomic_write
from billiard.exceptions import SoftTimeLimitExceeded
from celery import Task, shared_task
from requests.exceptions import RequestException

from promgen import metrics, models, notification, prometheus, settings, util

logger = logging.getLogger(__name__)


class BaseTaskWithRetry(Task):
    """
    Base task that retries indefinitely on SoftTimeLimitExceeded.

    Retry backoff have a fixed value of 5 seconds and no jitter, so that the retry delay time will
    be consistent and increased following the Exponential backoff algorithm after multiple retries.

    Celery does not natively support dead-letter queues (DLQs) when using Redis as a broker, so we
    implemented a custom solution within our Promgen tasks to handle retried tasks. When enabled,
    retried tasks will be routed to a queue named "promgen_dlq" for further inspection and handling.
    Otherwise, retried tasks will be sent back to the original queue. By default, this feature is
    disabled. To handle retried tasks in the DLQ, you can set up a separate worker that listens to
    the "promgen_dlq" queue by using the following command:
        celery -A promgen worker -l info --queues promgen_dlq
    """

    autoretry_for = (SoftTimeLimitExceeded,)
    max_retries = None  # Retry indefinitely
    retry_backoff = 5
    retry_jitter = False
    if getattr(settings, "CELERY_ENABLE_PROMGEN_DEAD_LETTER_QUEUE", False):
        retry_kwargs = {"queue": "promgen_dlq"}


@shared_task(base=BaseTaskWithRetry)
def index_alert(alert_pk):
    alert = models.Alert.objects.get(pk=alert_pk)
    labels = alert.json.get("commonLabels")
    for name, value in labels.items():
        models.AlertLabel.objects.create(alert=alert, name=name, value=value)


@shared_task(base=BaseTaskWithRetry)
def process_alert(alert_pk):
    """
    Process alert for routing and notifications

    We load our Alert from the database and expand it to determine which labels are routable

    Next we loop through all senders configured and de-duplicate sender:target pairs before
    queueing the notification to actually be sent
    """
    alert = models.Alert.objects.get(pk=alert_pk)
    routable, data = alert.expand()

    # For any blacklisted label patterns, we delete them from the queue
    # and consider it done (do not send any notification)
    blacklist = util.setting("alertmanager:blacklist", {})
    for key in blacklist:
        logger.debug("Checking key %s", key)
        if key in data["commonLabels"]:
            if data["commonLabels"][key] in blacklist[key]:
                logger.debug("Blacklisted label %s", blacklist[key])
                alert.delete()
                return

    # After processing our blacklist, it should be safe to queue our
    # alert to also index the labels
    index_alert.delay(alert.pk)

    # Now that we have our routable items, we want to check which senders are
    # configured and expand those as needed
    senders = collections.defaultdict(set)
    for label, obj in routable.items():
        logger.debug("Processing %s %s", label, obj)
        for sender in models.Sender.objects.filter(obj=obj, enabled=True):
            if sender.filtered(data):
                logger.debug("Filtered out sender %s", sender)
                continue
            if hasattr(sender.driver, "splay"):
                for splay in sender.driver.splay(sender.value, enabled=True):
                    senders[splay.sender].add(splay.value)
            else:
                senders[sender.sender].add(sender.value)

    for driver in senders:
        for target in senders[driver]:
            send_notification.delay(driver, target, data, alert_pk=alert.pk)


@shared_task(base=BaseTaskWithRetry)
def send_alert(sender, target, data):
    """
    Send alert to specific target

    alert_pk is used when querying our alert normally and is missing
    when we send a test message. In the case we send a test message
    we want to raise any exceptions so that the test function can
    handle it
    """
    logger.debug("Sending %s %s", sender, target)

    try:
        notifier = notification.load(sender)
        notifier._send(target, data)
    except ImportError:
        logging.exception("Error loading plugin %s", sender)
        raise
    except RequestException:
        logging.exception("Error sending notification %s", sender)
        raise
    except Exception:
        logging.exception("Unknown Error")
        raise


@shared_task(base=BaseTaskWithRetry)
def send_notification(*args, alert_pk, **kwargs):
    """
    Send notification to target

    This wraps send_alert, but wraps it so that we can keep track
    of the number of sent and error counts
    """
    started_time = models.Alert.objects.get(pk=alert_pk).created
    error = None

    try:
        send_alert(*args, **kwargs)
    except Exception as e:
        error = e
        util.inc_for_pk(models.Alert, pk=alert_pk, error_count=1)
        models.AlertError.objects.create(alert_id=alert_pk, message=str(e))
        if isinstance(e, SoftTimeLimitExceeded):
            # Allow Celery to handle retry logic
            raise
    else:
        util.inc_for_pk(models.Alert, pk=alert_pk, sent_count=1)

    finished_time = datetime.now(started_time.tzinfo)

    # Instrumentation metrics for alert notifications
    metrics.observe(
        name="promgen_alert_notifications_total",
        label_values={
            "sender_type": args[0],
            "hostname": socket.gethostname(),
        },
        value=1,
    )

    metrics.observe(
        name="promgen_alert_notification_duration_seconds",
        label_values={
            "status": "success" if not error else "fail",
            "sender_type": args[0],
            "hostname": socket.gethostname(),
        },
        value=(finished_time - started_time).total_seconds(),
    )

    if error:
        metrics.observe(
            name="promgen_alert_notifications_error_total",
            label_values={
                "error_type": util.categorize_error(error),
                "sender_type": args[0],
                "hostname": socket.gethostname(),
            },
            value=1,
        )


@shared_task(base=BaseTaskWithRetry)
def reload_prometheus():
    # from promgen import signals
    #
    # target = util.join_url(util.setting("prometheus:url"), "/-/reload")
    # response = util.post(target)
    # response.raise_for_status()
    # signals.post_reload.send(response)
    pass


@shared_task(base=BaseTaskWithRetry)
def clear_tombstones():
    target = util.join_url(util.setting("prometheus:url"), "/api/v1/admin/tsdb/clean_tombstones")
    response = util.post(target)
    response.raise_for_status()


@shared_task(base=BaseTaskWithRetry)
def write_urls(path=None, reload=True, chmod=0o644):
    if path is None:
        path = util.setting("prometheus:blackbox")
    with atomic_write(path, overwrite=True) as fp:
        # Set mode on our temporary file before we write and move it
        os.chmod(fp.name, chmod)
        fp.write(prometheus.render_urls())
    if reload:
        reload_prometheus()


def _reconcile_configs_for_server(directory, chmod, server, project_ids=None):
    host, port = server.rsplit(":", 1)
    shard = models.Prometheus.objects.get(host=host, port=int(port)).shard
    projects = None
    if project_ids is not None:
        projects = models.Project.objects.filter(pk__in=project_ids)

    # Render config
    rendered = prometheus.render_config_by_projects_and_shard(projects, shard)
    desired = {project_id: content.encode("utf-8") for project_id, content in rendered.items()}

    # Write config
    for project_id, content in desired.items():
        path = os.path.join(directory, f"project-{project_id}.yml")
        new_digest = b"#" + hashlib.sha256(content).hexdigest().encode("ascii") + b"\n"
        current_digest = None
        try:
            with open(path, "rb") as fp:
                current_digest = fp.readline(256)
        except FileNotFoundError:
            pass
        if new_digest == current_digest:
            continue
        with atomic_write(path, mode="wb", overwrite=True) as fp:
            os.chmod(fp.name, chmod)
            fp.write(new_digest)
            fp.write(content)

    # Clean up config
    if project_ids is None:
        candidates = []
        for entry in os.scandir(directory):
            match = re.fullmatch(r"project-([1-9][0-9]*)\.yml", entry.name)
            if match:
                candidates.append((int(match.group(1)), entry.path))
    else:
        candidates = [
            (project_id, os.path.join(directory, f"project-{project_id}.yml"))
            for project_id in project_ids
        ]
    for project_id, path in candidates:
        if project_id in desired:
            continue
        try:
            os.remove(path)
        except FileNotFoundError:
            pass


@shared_task(base=BaseTaskWithRetry)
def sanitize_config():
    """Full scrape configuration reconciliation on every server."""
    for server in models.Prometheus.objects.all():
        write_config.apply_async(queue=str(server), kwargs={"server": str(server)})


@shared_task(base=BaseTaskWithRetry)
def write_config(server, directory=None, reload=True, chmod=0o644, project_ids=None):
    if server is None:
        raise ValueError("server is required")

    if directory is None:
        directory = util.setting("prometheus:config_dir")

    _reconcile_configs_for_server(directory, chmod, server, project_ids)

    if reload:
        reload_prometheus()


@shared_task(base=BaseTaskWithRetry)
def write_rules(path=None, reload=True, chmod=0o644):
    if path is None:
        path = util.setting("prometheus:rules")
    with atomic_write(path, mode="wb", overwrite=True) as fp:
        # Set mode on our temporary file before we write and move it
        os.chmod(fp.name, chmod)
        fp.write(prometheus.render_rules())
    if reload:
        reload_prometheus()
