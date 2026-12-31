Prometheus Server
=================

One of Promgen's primary roles is to manage a list of targets for Prometheus to scrape.
For high availability, it is generally preferred to have multiple Prometheus servers running together.
There are multiple ways to deploy these targets to a Prometheus server.

.. _worker_model:

Worker Model (Push)
-------------------

.. image:: /images/worker.png

Promgen's Push mode relies on `celery <http://docs.celeryproject.org>`__ to push updates to Prometheus.
A Promgen worker is run on each Prometheus server which subscribes to a named queue to signal when to write
out an updated configuration file, and update Prometheus. Configure each worker to consume the registered
server's ``host:port`` queue.

Set ``prometheus:config_dir`` in Promgen's configuration to the scrape
configuration directory, for example:

.. code-block:: yaml

    prometheus:
      config_dir: /etc/prometheus/scrape_configs.d

The worker writes files directly to this directory, which must already exist
and be writable. Configure a separate directory for each server's worker. Each file is named
``project-<project-id>.yml`` and contains that project's ``scrape_configs``
for the server's datasource. Configure each Prometheus server to load its own
directory, for example:

.. code-block:: yaml

    scrape_config_files:
      - /etc/prometheus/scrape_configs.d/project-*.yml

Each enabled exporter with hosts produces a scrape job containing
``static_configs``. Projects with no eligible jobs have no file; reconciliation
removes an existing project file when it is no longer needed. The generated
files are scrape configurations, not ``file_sd_configs`` target lists.
Remove old target-list or aggregate scrape entries that load the same targets
to avoid duplicate scraping. Blackbox URL discovery remains separate and uses
``file_sd_configs``.

Every generated scrape job also has a ``fallback_scrape_protocol``. Set
``global_fallback_scrape_protocol`` in the Promgen admin configuration to a
protocol supported by your Prometheus version. It defaults to
``PrometheusText0.0.4`` and is used when a scrape response has a missing,
invalid, or unrecognized Content-Type. Prometheus must support the
``fallback_scrape_protocol`` scrape option. After changing this setting,
request a full reconciliation to update worker-generated files and reload
Prometheus; aggregate pull output reflects the setting on the next export.

Each file begins with ``#`` followed by a SHA-256 hash of its rendered YAML.
The worker compares this header before replacing a file and only reads the
header for that comparison. Changes to the body that leave the header intact
are therefore not detected. Replacements are atomic per file.

Request middleware batches affected project IDs by datasource and queues them
after their transactions commit. Nested batches share the same collection; a
full reconciliation request takes precedence over individual project IDs.
Code making changes outside a request must use ``batch_write_config()`` to
collect configuration notifications. Ordinary updates target the registered
servers for the affected datasources; a project moved between datasources is
queued for both its old and new datasource.

Some bulk operations do not emit model signals. In particular, ``Farm.refresh``
uses ``bulk_create`` for added hosts, so an addition alone does not enqueue a
scrape update. A later affected change or a manual full reconciliation is
needed to publish it.

``sanitize_config`` requests a full reconciliation for every registered
server. Celery Beat schedules it every 300 seconds by default. See
:ref:`celery_beat` for setup and configuration. To request a reconciliation
manually from a Promgen environment:

.. code-block:: bash

    promgen shell -c 'from promgen.tasks import sanitize_config; sanitize_config()'

The corresponding server workers must be running. A server removed from the
database is no longer discoverable by sanitization, and a reconciliation task
requires its server to remain registered. When a datasource and its server
records are deleted together, files on those former servers require separate
cleanup.

Targeted dispatch currently passes project IDs as a Python ``set``. With
Celery's default JSON serializer this cannot be serialized, so those tasks
fail to enqueue. Full sanitization does not send a project ID set.

The current ``reload_prometheus`` task is a no-op. Reload Prometheus separately
after updating scrape files when using a configuration that requires a reload.

.. code-block:: bash

    # Assuming we have a Prometheus shard named promshard and two servers we
    # may deploy the workers like this
    promgen register-server promshard prometheus001 9090
    promgen register-server promshard prometheus002 9090

    # Then on each Prometheus server, we would want to run a celery worker with
    # the queue name matching the host and port that we registered
    celery -A promgen -l info --queues prometheus001:9090
    # If running within docker, the same command would look like this
    docker run --rm \
        -v ~/.config/promgen:/etc/promgen/ \
        -v /etc/prometheus:/etc/prometheus \
        line/promgen worker -l info --queues prometheus001:9090


Cron Model (Pull)
-----------------

.. image:: /images/cron.png

In some cases it is not possible (or not desired) to install Promgen beside Prometheus.
In this case, Promgne's pull mode can be used by trigging a small script running from cron
or any other job framework. This only requires the server where Prometheus is running,
to be able to access Promgen over HTTP.

.. important::

    Create a Promgen user as a service account with the appropriate permissions, then
    generate an API token to access the API endpoints.

.. code-block:: bash

    #!/bin/sh
    set -e
    # Download the scrape configuration from Promgen to a temporary file
    # Permission required: "promgen.read_config"
    curl --fail --silent --show-error -H "Authorization: Token $PROMGEN_TOKEN" \
      http://promgen/api/v1/targets --output /etc/prometheus/targets.tmp
    test -s /etc/prometheus/targets.tmp
    mv /etc/prometheus/targets.tmp /etc/prometheus/promgen-scrape.yml
    # Tell Prometheus to reload
    curl -XPOST http://localhost:9090/-/reload

For this pull example, configure ``scrape_config_files`` to load
``/etc/prometheus/promgen-scrape.yml`` rather than the per-project wildcard.
The API returns an empty body when no jobs are generated; in that case this
example leaves the existing file in place. Service- and project-scoped target endpoints are available at
``/api/service/<name>/targets/`` and ``/api/project/<name>/targets/``, subject
to the user's access permissions.

The ``import-jobs`` command and the ``POST /api/v1/targets`` endpoint still
accept legacy JSON target lists, not the generated YAML scrape configuration.

If it's possible to install Promgen, then there is a Promgen helper command that
handles the same basic steps as the above command. This will however require
the Prometheus server to be able to access the same database as the Promgen
web instance.

.. code-block:: bash

    # Write one aggregate scrape configuration using an atomic replacement
    promgen export-targets /etc/prometheus/promgen-scrape.yml

When no jobs are available, file output contains ``scrape_configs: []``.
The ``--reload`` option calls ``reload_prometheus``, which is currently a no-op.


Filtering Targets
-----------------

Worker-generated files are already filtered to the server's datasource.
Aggregate pull output can contain several datasources. Its static targets carry
the ``__shard`` label; to filter them, add a relabel rule to each generated
scrape job, for example in a post-processing step:

.. code-block:: yaml

    scrape_configs:
    - job_name: 'example-project-1'
      static_configs:
      - targets: ['host.example.com:9100']
        labels:
          __shard: promshard
      relabel_configs:
      - source_labels: [__shard]
        regex: promshard
        action: keep

Promgen does not add this filter automatically. A worker overwrites its output
file on the next deployment, so apply any post-processing outside that managed
file before loading it in Prometheus.
