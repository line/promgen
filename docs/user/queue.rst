Distributed task queues
=======================

Promgen uses Celery as a distributed system to handle asynchronous tasks such as sending alert
notifications (see: :ref:`alert_worker`) or pushing updates to Prometheus (see: :ref:`worker_model`).

.. image:: /images/task_queues.png

Tasks are sent to workers using Redis as the message broker. Tasks that relate to a specific
Prometheus server, such as writing configuration files and reloading Prometheus, are sent to a queue
named after that server's ``host:port`` combination. Other tasks, such as sending alert
notifications, are sent to a default queue named "celery".

.. _celery_beat:

Periodic scrape reconciliation
------------------------------

Celery Beat schedules ``promgen.tasks.sanitize_config`` every 300 seconds by
default. The task requests a full scrape configuration reconciliation for
each registered Prometheus server. Beat schedules tasks; Celery workers execute
them.

Set ``CELERY_BROKER_URL`` for Beat and the workers, and run one Beat instance
for the deployment to avoid duplicate scheduling. See :ref:`worker_model` for
the Prometheus worker setup.

Start Beat in the same environment as Promgen, using a writable schedule file:

.. code-block:: sh

    celery -A promgen beat -l info -s /var/lib/promgen/celerybeat-schedule

Create the schedule file's parent directory beforehand and make it writable by
the Beat process. Set ``PROMGEN_CONFIG_SANITIZE_INTERVAL`` to change the interval
in seconds, then restart Beat. For example, ``600`` schedules reconciliation
every ten minutes. Keep the schedule file on persistent storage if its state
should survive restarts.

For Docker, set the following environment variables in your shell to the same
values used by the workers. This example uses a local schedule file inside the
container:

.. code-block:: sh

    docker run --rm --name promgen-beat \
      -v ~/.config/promgen:/etc/promgen/ \
      -e CELERY_BROKER_URL -e DATABASE_URL -e SECRET_KEY \
      line/promgen celery -A promgen beat -l info -s /tmp/celerybeat-schedule

Retrying Timed Out Tasks
-------------------------

Tasks that process for too long are automatically retried after a timeout period to avoid
stuck tasks. The timeout period is currently set to 30 seconds, but this can be adjusted
by modifying the `CELERY_TASK_SOFT_TIME_LIMIT` setting in the Promgen configuration.

Tasks that time out will be retried indefinitely until they succeed. This ensures that
important tasks, such as sending alert notifications, are not lost due to temporary issues.
The delay between retries increases exponentially to avoid overwhelming the system.

The Dead-letter Queue
-----------------------

By default, too many retried tasks can lead to a backlog of tasks in the queue, which can
cause delays in processing new tasks. To mitigate this, Promgen implements a dead-letter queue
mechanism. If the `CELERY_ENABLE_PROMGEN_DEAD_LETTER_QUEUE` setting is enabled, retried tasks
will be moved to a separate dead-letter queue named "promgen_dlq" instead of sending them back to
the original queue. This allows administrators to inspect and handle failed tasks separately without
affecting the processing of new tasks.

By default, this setting is disabled. After you enable it, you can set up a separate worker that
listens to the "promgen_dlq" queue to handle retried tasks by using the following command:

.. code-block:: none

    celery -A promgen -l info --queues promgen_dlq
