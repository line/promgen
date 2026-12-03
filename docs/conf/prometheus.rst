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

Set ``prometheus:targets`` in Promgen's configuration to the output file, for
example:

.. code-block:: yaml

    prometheus:
      targets: /etc/prometheus/promgen-scrape.yml

Promgen writes a YAML document containing ``scrape_configs``. Configure a
compatible Prometheus server to load that file from its main configuration:

.. code-block:: yaml

    scrape_config_files:
      - /etc/prometheus/promgen-scrape.yml

Each enabled exporter with hosts produces a scrape job containing
``static_configs``. The generated file is a scrape configuration, not a
``file_sd_configs`` target list. Remove any old ``file_sd_configs`` entry that
loads the same targets to avoid duplicate scraping. Blackbox URL discovery is
separate and continues to use ``file_sd_configs``.

When there are no enabled exporters with hosts, the renderer returns no
configuration. The worker and ``export-targets`` file output cannot write it;
the targets API returns an empty body.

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

Use the same ``scrape_config_files`` entry shown above. The API returns an empty
body when no jobs are generated; in that case this example leaves the existing
file in place. Service- and project-scoped target endpoints are available at
``/api/service/<name>/targets/`` and ``/api/project/<name>/targets/``, subject
to the user's access permissions.

The ``import-jobs`` command and the ``POST /api/v1/targets`` endpoint still
accept legacy JSON target lists, not the generated YAML scrape configuration.

If it's possible to install Promgen, then there is a Promgen helper command that
handles the same basic steps as the above command. This will however require
the Prometheus server to be able to access the same database as the Promgen
web instance.

.. code-block:: bash

    # Internally Promgen uses an atomic write function so you can give
    # it the path where you want to save it and have it --reload automatically
    promgen export-targets /etc/prometheus/promgen-scrape.yml --reload


Filtering Targets
-----------------

Generated static targets carry the ``__shard`` label. To filter by shard, add a
relabel rule to each generated scrape job, for example in a post-processing
step:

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
