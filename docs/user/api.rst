API
***

Prometheus Proxy API
====================

Promgen provides a simple proxy api to proxy certain requests across all managed
Prometheus nodes. See the `Prometheus API <https://prometheus.io/docs/prometheus/latest/querying/api/>`__ for more details


.. http:get:: /api/v1/label/(string:labelname)/values

.. http:get:: /api/v1/series

.. http:get:: /api/v1/query_range


Promgen API
===========

Promgen provides APIs to manage the configuration of Prometheus. They require authentication and the
appropriate permissions to access them.

.. http:post:: /api/v1/alerts

.. http:get:: /api/v1/targets

   Returns a YAML document with a ``scrape_configs`` list, despite the
   ``application/json`` response content type. The body is empty when no
   enabled exporter has hosts. Load the document through Prometheus
   ``scrape_config_files``, not ``file_sd_configs``.

   ``POST`` still expects the legacy JSON target list; it does not accept this
   YAML scrape configuration as input.

.. http:get:: /api/v1/rules

.. http:get:: /api/v1/urls

.. http:get:: /api/v1/host/(string:hostname)
