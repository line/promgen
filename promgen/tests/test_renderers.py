# Copyright (c) 2024 LINE Corporation
# These sources are released under the terms of the MIT license: see LICENSE

from constance.test import override_config
from django.urls import reverse
from yaml import safe_load

from promgen import models, prometheus, tests


class RendererTests(tests.PromgenTest):
    fixtures = ["testcases.yaml", "extras.yaml"]

    def setUp(self):
        self.user = self.force_login(username="admin")

    def test_global_rule(self):
        expected = tests.Data("examples", "export.rule.yml").yaml()
        response = self.client.get(reverse("api:all-rules"))
        self.assertEqual(response.status_code, 200)
        # The test client does not have a shortcut to decode yaml
        data = safe_load(response.content)
        self.assertEqual(data, expected)

    def test_global_targets(self):
        expected = tests.Data("examples", "export.targets.yml").yaml()
        response = self.client.get(reverse("api:all-targets"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(safe_load(response.content), expected)

    @override_config(global_fallback_scrape_protocol="OpenMetricsText1.0.0")
    def test_global_fallback_scrape_protocol(self):
        response = self.client.get(reverse("api:all-targets"))
        self.assertEqual(response.status_code, 200)
        jobs = safe_load(response.content)["scrape_configs"]
        self.assertTrue(jobs)
        self.assertTrue(
            all(job["fallback_scrape_protocol"] == "OpenMetricsText1.0.0" for job in jobs)
        )

        project = models.Exporter.objects.get(pk=1).project
        output = prometheus.render_config_by_projects_and_shard(
            projects=[project], shard=project.shard
        )
        jobs = safe_load(output[project.pk])["scrape_configs"]
        self.assertTrue(jobs)
        self.assertTrue(
            all(job["fallback_scrape_protocol"] == "OpenMetricsText1.0.0" for job in jobs)
        )

    def test_global_urls(self):
        expected = tests.Data("examples", "export.urls.json").json()
        response = self.client.get(reverse("api:all-urls"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), expected)

    def test_targets_with_query_params(self):
        exporter = models.Exporter.objects.get(pk=1)
        exporter.path = '/metrics?match[]={job="prometheus"}&param1=foo&param2=bar'
        exporter.save()

        expected = tests.Data("examples", "export.targets_with_query_params.yml").yaml()
        response = self.client.get(reverse("api:all-targets"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(safe_load(response.content), expected)
