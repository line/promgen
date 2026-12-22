# Changelog

# v0.76.0 - 2026-12-22

[INTERNAL] Bump actions/upload-pages-artifact from 5.0.0 to 5.0.1 #835
[IMPROVEMENT] Protect projects when deleting Shard #834
[CLEANUP] Remove unnecessary stuff from celery.py #832
[IMPROVEMENT] Use unique queue name when routing Celery tasks #831
[BUGFIX] Rules and URLs not deployed when moving project across hards #830
[IMPROVEMENT] Allow setting the password for the default admin user #828
[IMPROVEMENT] Require authorization for legacy APIs #825
[IMPROVEMENT] Require authentication for Proxy APIs #824
[IMPROVEMENT] Prevent users from deleting ambiguous Silences #827
[IMPROVEMENT] Not allow making useless silence #826
[IMPROVEMENT] Validate source rule before overriding #823
[IMPROVEMENT] Always redirect to Group Detail page after registering new Group #822
[BUGFIX] User can delete filter on notifier that does not belong to them #821
[BUGFIX] Users with View permissions can refresh farms #820
[BUGFIX] Users can access any alert detail page #819
[INTERNAL] Bump docker/login-action from 4.7.0 to 4.8.0 #818
[IMPROVEMENT] Display valid time range for Token Expiration DatePicker #817
[REFACTOR] Replace permission lists by constants #816
[IMPROVEMENT] Always use the light theme for Rapidoc #815

# v0.75.0 - 2026-10-27

[INTERNAL] Bump docker/login-action from 4.6.0 to 4.7.0 #813
[INTERNAL] Bump actions/setup-python from 7.0.0 to 7.1.0 #812
[IMPROVEMENT] Validate content object when testing a new Rule #811
[IMPROVEMENT] Change method of Rule test API to POST #810
[IMPROVEMENT] Specify required permissions for each API #807
[IMPROVEMENT] Allow Viewer to test a Notifier #808
[BUGFIX] Incorrect type for content_type field in API filters #809
[IMPROVEMENT] More user-friendly messages for test Rule API #805
[IMPROVEMENT] Add ALLOWED_HOSTS to sample command #319
[IMPROVEMENT] Add v2 API for testing Exporters #802
[BUGFIX] Prometheus or Alertmanager path prefix dropped #799
[BUGFIX] DRF Spectacular renders wrong API Specification for test APIs #804
[IMPROVEMENT] Remove leading slash from rule test API endpoint #803
[IMPROVEMENT] Allow testing rules through API #801
[IMPROVEMENT] Allow testing notifiers through API #800

# v0.74.1 - 2026-10-01

[IMPROVEMENT] Add number of Samples to the result of ExporterScrape #797
[IMPROVEMENT] Allow exporter tables to fit long strings #796
[IMPROVEMENT] Prefetch custom labels when rendering config #795

# v0.74.0 - 2026-09-29

[BUGFIX] test_rest_user sometimes fail #793
[BUGFIX] No validations for owner permissions assignment via API #792
[BUGFIX] Hosts can be registered to non-local farms #791
[BUGFIX] Email notifier's value not validated through APIs #790
[BUGFIX] V2 API logs not displayed as expected #789
[BUGFIX] Group creator not added as Admin #788
[IMPROVEMENT] Add docs for Promgen API configuration #787
[IMPROVEMENT] Update permissions docs #785
[IMPROVEMENT] Add docs for custom labels #784
[INTERNAL] Bump docker/build-push-action from 7.3.0 to 7.4.0 #783
[IMPROVEMENT ] Better logic for project parent and ownership #782
[IMPROVEMENT] Specify token expiration in days #781
[IMPROVEMENT] Add APIs for managing user tokens #780
[IMPROVEMENT] Use datetime picker for token expiration #779
[IMPROVEMENT] Support custom labels for Service and Project #777
[BUGFIX] Fix activateTabFromHash function for weird hash values #778
[IMPROVEMENT] Feature: Knox Authentication #775
[INTERNAL] Bump actions/deploy-pages from 5.0.0 to 5.0.1 #776
[IMPROVEMENT] Add Custom Exception Handler for Django REST Framework #774
[IMPROVEMENT] Support for logging in API v2 #773
[IMPROVEMENT] Query Hosts exactly by hostname on the HostDetail page #771
[IMPROVEMENT] Use Farms in plural on the HostDetail page #772
[IMPROVEMENT] Avoid wrong notification caused by unrelated Alert #770
[IMPROVEMENT] Display rules on HostDetail page in a better way #769
[IMPROVEMENT] Add new APIs for overriding Rule #764
[BUGFIX] Validate email address for email notifier #767
[BUGFIX] Not allow registering Project to disabled Shard #765
[IMPROVEMENT] Specify field type for Rule serializer's labels and annotations #766
[IMPROVEMENT] Add new APIs for integrating with Site #762
[IMPROVEMENT] Change the serializer class of Registering Rule API #763
[IMPROVEMENT] Add new APIs for integrating with Shard #761
[IMPROVEMENT] Add new APIs for integrating with User #760
[INTERNAL] Bump docker/login-action from 4.5.1 to 4.6.0 #759
[IMPROVEMENT] Add new APIs for integrating with Service #758
[IMPROVEMENT] Add new APIs for integrating with Project #755
[IMPROVEMENT] Redesign the Grant Permissions UI in the Members Tab #756
[INTERNAL] Bump docker/login-action from 4.4.0 to 4.5.1 #757
[IMPROVEMENT] Add new APIs for integrating with Group #752
[INTERNAL] Bump actions/checkout from 7.0.0 to 7.0.1 #751
[INTERNAL] Bump actions/setup-python from 6.3.0 to 7.0.0 #750
[IMPROVEMENT] Add new APIs for integrating with URL #747
[IMPROVEMENT] Add Django SRI #749
[BUGFIX] Rapidoc checksum mismatch in Production #748
[IMPROVEMENT] Update notifier API to return both value and alias fields #746
[INTERNAL] Bump docker/metadata-action from 6.1.0 to 6.2.0 #745
[INTERNAL] Bump docker/login-action from 4.2.0 to 4.4.0 #744
[INTERNAL] Bump docker/build-push-action from 7.2.0 to 7.3.0 #743
[INTERNAL] Bump actions/setup-python from 6.2.0 to 6.3.0 #742
[INTERNAL] Bump actions/checkout from 6.0.3 to 7.0.0 #741
[IMPROVEMENT] Add new APIs for integrating with Exporter #740
[IMPROVEMENT] Add new APIs for integrating with Farm #739
[INTERNAL] Bump actions/checkout from 6.0.2 to 6.0.3 #738
[IMPROVEMENT] Add new APIs for integrating with Rule #737
[IMPROVEMENT] Add new APIs for Notifiers #733
[INTERNAL] Bump docker/metadata-action from 6.0.0 to 6.1.0 #736
[INTERNAL] Bump docker/login-action from 4.1.0 to 4.2.0 #735
[INTERNAL] Bump docker/build-push-action from 7.1.0 to 7.2.0 #734
[IMPROVEMENT] Remove the trailing slash in v2 APIs #732
[IMPROVEMENT] Initialize v2 API #731
[IMPROVEMENT] Add metrics to monitor requests to Promgen #729
[BUGFIX] Fix alertmanager config path in docker compose #728
[INTERNAL] Bump docker/build-push-action from 7.0.0 to 7.1.0 #726
[INTERNAL] Bump actions/upload-pages-artifact from 4.0.0 to 5.0.0 #725
[INTERNAL] Bump docker/login-action from 4.0.0 to 4.1.0 #724
[BUGFIX] Fix wrong classification of sending alert error #723
[IMPROVEMENT] Remove compiled messages from source code #722
[IMPROVEMENT] Support query parameters in metrics path #713
[INTERNAL] Bump actions/deploy-pages from 4.0.5 to 5.0.0 #720
[REFACTOR] Replace UTCToFormattedLocalDateTime with mixins.time #721
[IMPROVEMENT] Support editing silence #716
[BUGFIX] Create silences with timezone-aware dates #715
[IMPROVEMENT] Show full name and email in user select dropdown #718
[IMPROVEMENT] Facilitate creating silences from past alerts #717
[IMPROVEMENT] Add API to get Shard's projects #714
[CLEANUP] Remove API to get Shard's services #719
[IMPROVEMENT] Auto-add Service and Project labels for URL silence #712
[IMPROVEMENT] Set a timeout for the ExporterScrape view #710
[CLEANUP] Remove unused PAGERDUTY_SEVERITY_MAP in settings #711

# v0.73.0 - 2026-03-10

- [INTERNAL] Bump docker/build-push-action from 6.19.2 to 7.0.0 #709
- [INTERNAL] Bump docker/login-action from 3.7.0 to 4.0.0 #708
- [INTERNAL] Bump docker/metadata-action from 5.10.0 to 6.0.0 #707
- [IMPROVEMENT] Add documentation Email and Slack notifiers #705
- [IMPROVEMENT] Add migration check #704
- [IMPROVEMENT] Sort the Probe list #703
- [BUGFIX] Add missing migration for MetricSample model #702
- [IMPROVEMENT] Support multiple PagerDuty back ends #700
- [INTERNAL] Bump docker/build-push-action from 6.18.0 to 6.19.2 #698
- [IMPROVEMENT] Show default value when Exporter's path is empty #696
- [IMPROVEMENT] Fix UI quirks when showing notifier's value #695
- [IMPROVEMENT] Add per-object permission checks #658

# v0.72.4 - 2026-02-12

- [IMPROVEMENT] Add Alertmanager notifier #694
- [IMPROVEMENT] Pin Ruff's version #693
- [INTERNAL] Bump docker/login-action from 3.6.0 to 3.7.0 #691
- [IMPROVEMENT] Automatically set created_by field when creating new Silence #688
- [IMPROVEMENT] Notifiers: Add support for PargerDuty #686
- [INTERNAL] Bump actions/setup-python from 6.1.0 to 6.2.0 #690
- [INTERNAL] Bump actions/checkout from 6.0.1 to 6.0.2 #689
- [IMPROVEMENT] Alert notifications instrumentation #687
- [IMPROVEMENT] Implement a Retry Mechanism for Celery Tasks #680
- [BUGFIX] Registering an invalid URL causes an internal error #685
- [IMPROVEMENT] Add Merge Users feature #683
- [DOCUMENTATION] Add Promgen Task Queues explanation #684
- [INTERNAL] Bump actions/checkout from 5.0.1 to 6.0.1 #682
- [INTERNAL] Bump actions/setup-python from 6.0.0 to 6.1.0 #679
- [INTERNAL] Bump docker/metadata-action from 5.8.0 to 5.10.0 #678
- [INTERNAL] Bump actions/checkout from 5.0.0 to 5.0.1 #676
- [BUGFIX] Fix overflow issue in the User Column of the Audit Table #675
- [IMPROVEMENT] Show Alert's raw data inside modal #674
- [IMPROVEMENT] Use fixed layout for Audit logs table #673
- [IMPROVEMENT] Fix UI quirks in some tables #672
- [BUGFIX] Wrong alert rule operator in docs example #671

# v0.72.3 - 2025-11-07

- [IMPROVEMENT] Document permission system #668
- [SECURITY] Update django to 4.2.26 #667
- [BUGFIX] User notifier stops working after changing username #665
- [BUGFIX] Some links from audit logs don't work #664
- [BUGFIX] User may end up with two different permissions  #663
- [BUGFIX] Project owner without admin permission #661
- [IMPROVEMENT] Add Audit Logs when assigning or removing permission for a Group #662

# v0.72.2 - 2025-10-16

- [BUGFIX] Fix deleting projects without farm #659

# v0.72.1 - 2025-10-01

- [BUGFIX] Remove excluded "farm" field from ProjectSerializer #657
- [IMPROVEMENT] Always use same confirmation question to delete Farm #655
- [INTERNAL] Bump docker/login-action from 3.5.0 to 3.6.0 #654
- [IMPROVEMENT] Use One-To-One relationship between Farm and Project #652
- [IMPROVEMENT] Prevent users from accessing the default group #653
- [IMPROVEMENT] Prevent future errors in migration files #651
- [IMPROVEMENT] Clean up orphan farms #650
- [IMPROVEMENT] Prevent future problems with remove_farm_perms migration #649
- [IMPROVEMENT] Make farm a child of project #648
- [IMPROVEMENT] Support searching for Groups #647
- [INTERNAL] Bump actions/setup-python from 5.6.0 to 6.0.0 #645
- [IMPROVEMENT] Integrate per-object-permission with the Group model #644
- [BUGFIX] Allow filtering Group in Audit Logs #643
- [IMPROVEMENT] Add organizing users in groups #641
- [BUGFIX] Fix wrong formatted string in locale file #642
- [IMPROVEMENT] Add auto-complete box for choosing user #639
- [INTERNAL] Bump actions/upload-pages-artifact from 3.0.1 to 4.0.0 #638
- [BUGFIX] Add superusers to UserPermissionForm's choices #640

# v0.72.0 - 2025-08-15

- [IMPROVEMENT] Check ruff format in GitHub Actions #636
- [IMPROVEMENT] Run ruff lint in GitHub Actions #635
- [IMPROVEMENT] Support changing member's role on UI #634
- [IMPROVEMENT] Add audit logs when assigning or removing permissions #633
- [IMPROVEMENT] Keep parent info in audit logs #632
- [INTERNAL] Bump actions/checkout from 4.2.2 to 5.0.0 #631
- [BUGFIX] Perform settings override as a last action #630
- [IMPROVEMENT] Allow defining members for Service, Project and Farm #626
- [IMPROVEMENT] Activate a tab based on the hash value of the URL #629
- [INTERNAL] Bump docker/login-action from 3.4.0 to 3.5.0 #627
- [INTERNAL] Bump docker/metadata-action from 5.7.0 to 5.8.0 #628
- [IMPROVEMENT] Support all operators for silences #620
- [IMPROVEMENT] Using only one UI for showing Active Silences #624
- [IMPROVEMENT] Add Edit button when showing the rule list #623

# v0.71.0 - 2025-07-02

- [BUGFIX] Add missing opening div tag #621
- [IMPROVEMENT] Sort the Farm's sources on the Project Detail page #618
- [IMPROVEMENT] Organize the Project Detail Page with Tabs #617
- [IMPROVEMENT] Move buttons to Rule Detail page from Rule Update page #619
- [BUGFIX] Make notifier's filters not editable if 'show_edit' is false #616
- [SECURITY] Not provide query results when testing Rule #614
- [BUGFIX] Fix error messages showed when testing a site rule #615
- [BUGFIX] Remove empty row when registering a new project #613
- [BUGFIX] Fix shard unchecked when updating a project with an invalid form #612
- [BUGFIX] Fix the breadcrumb of the Service Update page #611
- [BUGFIX] Global messages: Use the right CSS class for errors #610
- [IMPROVEMENT] Python files cleanup #609
- [IMPROVEMENT] Align the form field with its label #608

# v0.70.0 - 2025-06-04

- [IMPROVEMENT] Make owner fields not nullable #581
- [IMPROVEMENT] Permission check for Alertmanager #595
- [IMPROVEMENT] Fix UI quirks in the Farm Register page #604
- [IMPROVEMENT] Add 'Token' panel to UI #596
- [IMPROVEMENT] Fix UI quirks in Farm detail page #602
- [IMPROVEMENT] Set owner when adding external farms #599
- [IMPROVEMENT] Improve the feature displaying data source load #597
- [IMPROVEMENT] Preventing the browser from caching promgen.vue.js file #600
- [IMPROVEMENT] Rename some buttons #598
- [IMPROVEMENT] Disengage Farm Update from Project #594
- [IMPROVEMENT] Use DRF's APIView for AlertReceiver API #591
- [IMPROVEMENT] Fix LegacyKeyValueFormat warnings in Dockerfile #589
- [CLEANUP] Delete the unused template file url_form.html #592
- [BUGFIX] Fix external Farm linkage #605
- [BUGFIX] Trim whitespaces of search input #593
- [BUGFIX] "Home" link in some breadcrumbs redirects to "Services" page #588
- [INTERNAL] Bump docker/build-push-action from 6.17.0 to 6.18.0 #601
- [INTERNAL] Update CODEOWNERS #606
- [INTERNAL] Bump docker/build-push-action from 6.16.0 to 6.17.0 #590
- [INTERNAL] Bump docker/build-push-action from 6.15.0 to 6.16.0 #587
- [INTERNAL] Bump actions/setup-python from 5.5.0 to 5.6.0 #586

# v0.69.0 - 2025-04-25

- [IMPROVEMENT] Return owner name in Farm API #583
- [IMPROVEMENT] Add owner field to Farm object #582

# v0.68.0 - 2025-03-13

- [SECURITY] Remove 'authorization' field from the retrieve Shard API #576

# v0.67.1 - 2025-03-04

- [BUGFIX] Misleading =~ operator in silence form #570
- [BUGFIX] Display active silences and rules for service #568
- [IMPROVEMENT] Improve UI/UX of the global list of silence #569
- [BUGFIX] templates/service_detail: Show description #567

# v0.67.0 - 2025-02-26

- [BUGFIX] Add a missing migration for the change in regex validation #564
- [IMPROVEMENT] Improve the UI/UX of Promgen #563
- [IMPROVEMENT] Handle query for the audit logs of deleted objects #558
- [BUGFIX] Store the correct rule ID in rule annotation #556
- [IMPROVEMENT] Organize Service View Page with Tabs #551
- [IMPROVEMENT] Truncate long silence matchers #550
- [IMPROVEMENT] Service: Group action buttons inside a dropdown menu #546

# v0.66.0 - 2024-09-25

- [IMPROVEMENT] Test metrics validity when testing Exporter #526
- [IMPROVEMENT] Shard: Add support for Authorization header #518
- [BUGFIX] Fix promql-query Vue component rendering #516
- [INTERNAL] Upgrade Celery #514
- [INTERNAL] Django upgrade fixes #515
- [INTERNAL] Update dependencies #513
- [INTERNAL] Update mysql settings in docker-compose #509

# v0.65.0 - 2024-05-16

- [BUGFIX] Fix testing Rule query before saving #510

# v0.64.0 - 2024-04-30

- [BUGFIX] Fix search: Be more specific with v-pre #506

# v0.63.0 - 2024-04-25

- [BUGFIX] views/NotifierUpdate: Escape square brackets in global message #503
- [BUGFIX] global_messages: Move v-pre to a more specific place #502
- [BUGFIX] templates: Add v-pre to protect against XSS #501
- [INTERNAL] Routine Dependabot updates #500
- [INTERNAL] Bump actions/checkout from 4.1.2 to 4.1.3 #499

# v0.62.0 - 2024-04-22

- [BUGFIX] Use additional v-pre tags to avoid issues with user input. #498
- [BUGFIX] Fix for foreign key check regarding m2m #497
- [BUGFIX] Reset self.object on form_invalid #496
- [BUGFIX] Fix notification splay #494
- [INTERNAL] Upgrade to Django 4.2 #495
- [INTERNAL] Migrate Black to Ruff for code formatting #487
- [IMPROVEMENT] Rewrite filter from jQuery to regular JavaScript #486

# v0.61.0 - 2024-03-04

- [BUGFIX] Stricter validation for object names #476
- [IMPROVEMENT] Rewrite copyto attribute in plain javascript #482
- [IMPROVEMENT] Update to Alertmanager v2 API #481
- [INTERNAL] Adopt pyproject.toml #479
- [INTERNAL] Update various packages #480

# v0.60.0 - 2024-01-26

- [IMPROVEMENT] Add notifiers to audit logs #473
- [IMPROVEMENT] Audit logs: Show projects for services #472
- [BUGFIX] Fix silence form's delete label #468
- [BUGFIX] Rule: Check content_object before accessing it #470

# v0.59.0 - 2023-12-11

- [IMPROVEMENT] notification/webhook: Add alias field #462
- [DOCUMENTATION] Fix Promgen init documentation #459
- [DOCUMENTATION] Update terms in documentation #448
- [IMPROVEMENT] Migrate to Vue 3 #442
- [INTERNAL] Convert Vue filters into methods #441
- [INTERNAL] Reorganize Vue templates #440
- [INTERNAL] Remove envdir #439
- [BUGFIX] Fix check for invalid annotation name #437
- [BUGFIX] Fix instance of Rule.add_label #436
- [BUGFIX] Fix for rule prefetch on /search #435

# v0.58.0 - 2023-08-07

This release is primarily focused on upgrading Python version and assorted package versions.

- [BUGFIX] Fix testing site rules with expected_labels #425
- [BUGFIX] Stricter checks about silencing global rules #433
- [IMPROVEMENT] Add debug warning to top of page #426
- [IMPROVEMENT] Additional alert filters #432
- [INTERNAL] Convert Rule label/annotation storage to JsonField #427
- [INTERNAL] Update requirements #431
- [INTERNAL] Upgrade to Python3.9 #429
- [INTERNAL] Use ruff for formatting #434

# v0.57.0 - 2023-06-12

- [BUGFIX] Fix DatasourceList view #405
- [IMPROVEMENT] Improve notifiers description #417
- [IMPROVEMENT] Rule Test should check for unrelated labels #424
- [IMPROVEMENT] Show rule description in rule page #403
- [INTERNAL] Migrate more tests to use fixtures #418
- [INTERNAL] Update docker-compose demo environment #402
- [INTERNAL] Upgrade to use pip-compile #406
- [INTERNAL] Use Black to format #416

# v0.56.0 - 2022-07-29

- [BUGFIX] Fix handling of kwargs in skip_raw decorator #396
- [BUGFIX] Fix missing `load i18n` tag #395
- [IMPROVEMENT] Improve styling in new rule form #394
- [IMPROVEMENT] More descriptive home page when no subscribed services #399
- [INTERNAL] Regroup and improve web test cases #398
- [INTERNAL] Run pyupgrade on code in prep for more lint cleanup #397

# v0.55 - 2022-05-31

- [BUGFIX] Fix for duplicate user subscribe #389
- [BUGFIX] Fix missing closing div tag which triggered VueJS error #385
- [BUGFIX] Hostname validator based off URLValidator #383
- [BUGFIX] Update validator to allow hostname only entries #386
- [CHANGE] Enable copied rules by default #391
- [IMPROVEMENT] Add support for SENTRY_SEND_DEFAULT_PII flag #393
- [IMPROVEMENT] Package updates #392
- [IMPROVEMENT] Support help_menu.inc.html override #388
- [IMPROVEMENT] Unify text on register buttons #390
- [INTERNAL] Update tests to use common test fixtures for better consistency #384

# v0.54 - 2022-01-24

- [BUGFIX] envdir import fix #379
- [BUGFIX] Missing CSRF token on API page #374
- [BUGFIX] Use RegexValidator for validating hostnames #380
- [CLEANUP] Remove unused JS dependencies #378
- [IMPROVEMENT] Improve list rendering in Vue #373
- [IMPROVEMENT] Improve performance of rendering alerts and silences #372
- [IMPROVEMENT] Move silence form to a separate component #377
- [IMPROVEMENT] Replace Moment with Luxon #375

# v0.53 - 2021-11-10

- [BUGFIX] Fix rest_framework/js reference #365
- [CHANGE] Stricter scrape test to better match Prometheus #366
- [IMPROVEMENT] Make RuleDetail page a bit more readable #368
- [IMPROVEMENT] Use v-model.lazy to reduce input lag #370
- [INTERNAL] Django version update #371
- [INTERNAL] Fix quotes to avoid confusing the html linter #369

# v0.52 - 2021-08-23

- [CHANGES] Notification handling improvements #348
- [CHANGES] Use ManifestStaticFilesStorage for cache busting #356
- [DOCUMENTATION] add databse migration command in README.md #358
- [IMPROVEMENT] Change history dropdown #364
- [IMPROVEMENT] Fix Codespell errors #362
- [IMPROVEMENT] Show datasource load with colors #359
- [IMPROVEMENT] Update scrape to mimic Prometheus headers #357

# v0.51 - 2021-05-21

- [BUGFIX] Ensure that our splay query cannot fail on DoesNotExist #340
- [BUGFIX] User notifier should only return enabled senders #345
- [CHANGE] Remove ikasan notifier #331
- [CHANGE] Stubs for including extra help information #333
- [CHANGE] Rename "Shard" to "Datasource" #309
- [DOCUMENTATION] Use Github pages for canonical documentation #332
- [IMPROVEMENT] Allow custom proxy for Slack notifier #336
- [INTERNAL] Upgrade to Django 3.2 #338

# v0.50 - 2021-03-03

- [IMPROVEMENT] Improved Alert detail view #313
- [BUGFIX] Move checks that require database, to post_migrate #314

# v0.49 - 2021-02-02

- [BUGFIX] Fix some timezone display bugs for alerts page and silence menus #306
- [BUGFIX] Fix typo in 'No results' message #292
- [BUGFIX] Split bootstrap checks to avoid check errors #303
- [DOCUMENTATION] Add note about reporting vulnerability #298
- [DOCUMENTATION] Update install docs to mention Makefile #299
- [IMPROVEMENT] Link back to Promgen in processed alert #307

# v0.48 - 2020-07-21

- [BUGFIX] Fix checks that rely on database connection #280
- [BUGFIX] Fix overflow formatting for notifiers #290
- [BUGFIX] Use alternate Vue delimiters to fix double rendering bugs #288
- [INTERNAL] Bump django from 2.2.10 to 2.2.13 #284

# v0.47 - 2020-05-14

- [BUGFIX] Fix our check warning messages #277
- [BUGFIX] Add scroll bar to notifier table #273
- [INTERNAL] Refactoring and cleaning up `promgen bootstrap` #270
- [ENHANCEMENT] Use the django checks framework to diagnose common errors #271
- [ENHANCEMENT] Select multiple servers to silence #268

# v0.46 - 2020-04-01

Breaking

Promgen no longer defaults `ALLOWED_HOSTS = ['*']` so deployments should set it properly.
You can also export `ALLOWED_HOSTS=*` to disable this check

See: https://docs.djangoproject.com/en/2.2/ref/settings/#std:setting-ALLOWED_HOSTS

- [BUGFIX] Fix unique_together for Exporter #267
- [BUGFIX] Fix Makefile command #265
- [BUGFIX] Fix exporter test button #263
- [BUGFIX] Fix missing scheme on default exporter #259
- [BUGFIX] Fix test data for notifier test #257
- [BUGFIX] Fix missing error message with duplicate Rule name #254
- [BUGFIX] Fix race condition between process and index alerts #251 #250
- [ENHANCEMENT] Allow toggling notifiers #258
- [ENHANCEMENT] Allow quick access to Prometheus ui from Project #252

# v0.45 - 2020-03-02

- [BUGFIX] Update to redirect to correct location #246
- [ENHANCEMENT] Allow filtering alerts on alert list page #242
- [INTERNAL] Cleanup some minor migration issues #241
- [INTERNAL] Clenaup test cases #243
- [INTERNAL] Helper to rewrite query string for paginated lists #244
- [INTERNAL] Refactoring help_text #237
- [INTERNAL] Rename commands to better group similar functionality #247
- [INTERNAL] Update circleci config #245

## v0.44 - 2020-02-21

- [BUGFIX] Add missing duration label to rules page #238
- [BUGFIX] Fix for labelvalues #234, #240
- [ENHANCEMENT] Support http/https when configuring exporters #235

## v0.43 - 2020-02-12

- [BUGFIX] Fix login redirect with social auth #230
- [BUGFIX] Add validation to Shard, Service, Project, and Farm name #228
- [INTERNAL] Start refactoring api into `/rest/` namespace #224
- [BUGFIX] Fixes to unit tests to avoid signal errors #216
- [DOCUMENTATION] Fix reference to old endpoint #206

## v0.42 - 2019-12-03

- [BUGFIX] Pin kombu to 4.6.3 to fix bug with redis exchange #197
- [IMPROVEMENT] Show read-only view of incoming alerts #199
- [IMPROVEMENT] Tracking for failed alerts #200
- [INTERNAL] Refactor Metrics collector #201

## v0.41 - 2019-11-12

- [BUGFIX] Catch ConnectionError and RequestException for better results #191
- [BUGFIX] Rule.content_object should use our Site proxy module #194
- [BUGFIX] Update test data for Alertmanager #196
- [IMPROVEMENT] Add `promgen register-host` to register host from command line #193
- [IMPROVEMENT] Add `promgen register-job` to register job from command line #192

## v0.40 - 2019-10-28

- [BUGFIX] Disable button when no farm assigned #188
- [BUGFIX] Fix hostname validation #181
- [BUGFIX] Fix HTTP 405 when updating a rule #176
- [BUGFIX] Fix output from `promgen rules` command #186
- [BUGFIX] Fix rule import #189
- [BUGFIX] Fixes for Docker build #174
- [BUGFIX] pk should always be an integer #178
- [CHANGE] Rewrite exporter test button in Vue #187
- [DOCUMENTATION] Fix method for route #185
- [IMPROVEMENT] Add custom promql-query tag #184
- [IMPROVEMENT] Settings helper for Promgen config #183
- [INTERNAL] Refactor unittests #166
- [INTERNAL] Upgrade Django to 2.2.4 #175

Breaking

- `config_writer:path` changes to `prometheus:targets`
- `alert_blacklist` changes to `alertmanager:blacklist`

See `promgen/tests/examples/promgen.yml`

## v0.39 - 2019-08-19

- [BUGFIX] Fix queries for promgen.Rule and promgen.Site #170
- [BUGFIX] Fix rule import for Project/Service #165
- [BUGFIX] Migrate from sites.site to promgen.site to fix references #164
- [IMPROVEMENT] Add PROMGEN_SCHEME to support https links #160
- [IMPROVEMENT] Add silence button to blackbox exporter entries #156
- [IMPROVEMENT] Import probe config from blackbox_exporter #155
- [IMPROVEMENT] Read-only rule page #169
- [INTERNAL] Cleanup URL paths #167
- [INTERNAL] Minor version updates and Dockerfile cleanup #163
- [INTERNAL] Refactor apk commands in Dockerfile #172
- [INTERNAL] Refactor macro for common use case #168
- [INTERNAL] Remove fragile celery metrics #171

## v0.38 - 2019-07-03

- [CHANGE] Remove old Prometheus v1 rule format #148
- [IMPROVEMENT] Support selecting probe module for blackbox monitoring #154
- [IMPROVEMENT] When listing rules, show rule specific labels #153

Setting for `url_writer` changes to `prometheus:blackbox`

See `promgen/tests/examples/promgen.yml`

## v0.37 - 2019-06-17

- [INTERNAL] Upgrade to Django 2.2.x #152
- [BUGFIX] Fix rule rendering table on host detail page #151
- [BUGFIX] Fix rendering errors with Silence/Alert dropdowns #150
- [BUGFIX] Fix search page rendering #149
- [INTERNAL] Move remaining celery tasks to tasks.py #139

## v0.36 - 2019-05-29

- [CHANGE] Refactor shard assignment from service to Project #147

## v0.35 - 2019-04-16

- [BUGFIX] Refactor rule validation to take into account labels and annotations #144
- [BUGFIX] Move promtool validation into RuleForm.clean #142
- [INTERNAL] Update various dependencies #143
- [IMPROVEMENT] Add proxy for /api/v1/labels #140
- [IMPROVEMENT] Use django-filters for api filtering #126

## v0.34 - 2019-03-13

This release adds support for filters for notifications. Alerts can be filtered so that different notification targets can be restricted by label. For example, sending urgent messages directly to LINE but sending less urgent messages to be logged to slack

- [INTERNAL] Refactor how we proxy errors #136
- [BUGFIX] Fix arguments for create/filter/get_or_create #137
- [BUGFIX] Fix filterActiveSilences condition #135
- [FEATURE] Implement sender whitelist filters #132
- [INTERNAL] Refactor Breadcrumb from template to simple_tag #133
- [INTERNAL] Refactor manager class and validators #131

## v0.33 - 2019-03-01

- [BUGFIX] Fix computed labels #129
- [BUGFIX] Fix validation of silence duration #130
- [IMPROVEMENT] Add logo + favicon #128
- [IMPROVEMENT] Various page query optimizations #127

## v0.32 - 2019-02-22

- [IMPROVEMENT] Add button to silence a single alert #125
- [CHANGES] Rewritten display of alerts and silences to use vuejs #124
- [INTERNAL] Split proxy views to their own module #123
- [IMPROVEMENT] Add default notifier when subscribing #122
- [BUGFIX] Validate URL field for notifications #121
- [ENHANCEMENT] Improvements to Admin Alert view #116

## v0.31 - 2018-12-05

- [BUGFIX] Ensure that invalid annotations are caught #113
- [CHANGES] Bump Python to 3.6 and use Pipfile for easier development onboarding #109
- [CHANGES] Update Django version #107
- [ENHANCEMENT] Add 'owner' field for Projects and Services #111
- [ENHANCEMENT] Initial read-only API provided by django-rest-framework #112
- [ENHANCEMENT] New homepage to show subscribed services #105
- [ENHANCEMENT] Refactor to support Project and Site rule exports #104
- [ENHANCEMENT] Support adding exporter defaults from admin gui #114

## v0.30 - 2018-10-02

- [BUGFIX] Fix for missing promtool validation error #103
- [BUGFIX] Fix reference to self.get_object() in RuleToggle #99
- [CHANGE] Refactor notifications queue for audibility and reliability #94
- [CHANGE] Add prune-alerts command #106

This version refactors the alert sender queue to better separate responsibility between components and to provide a more auditable record of received alerts

## v0.29 - 2018-08-28

- [IMPROVEMENT] Implement Django permissions for Rule editor #96

This first version implements permissions primarily for common, shared rules to reduce the chance of accidentally modifying the parent rule. In the future, permissions will be applied to more objects. Migrations will automatically create a Default group in the Django admin.

## v0.28 - 2018-08-01

- [CHANGE] Update to Django 2.0 #82
- [CHANGES] Re-add link to shard #91
- [IMPROVEMENT] Add /api/v1/query proxy #88
- [IMPROVEMENT] Add help text describing job label usage #93
- [IMPROVEMENT] RuleTest will test against all Prometheus instances #90

## v0.27 - 2018-06-14

- [BUGFIX] Fix parsing error with silence end date
- [BUGFIX] Fix webhook POST data
- [CHANGE] Update Celery version for bug fix
- [IMPROVEMENT] Cleanup some page headers to make navigation easier
- [IMPROVEMENT] Simple proxy page for `/graph` view
- [IMPROVEMENT] Speed up services page with prefetch_related_objects
- [IMPROVEMENT] Support entering comma separated list of hosts
- [IMPROVEMENT] Support for disabling a shard (disables adding new services)
- [IMPROVEMENT] Use css grid to improve readability of long pages
- [IMPROVEMENT] Warn if parent rull is missing macro

## v0.26 - 2018-03-12

- [BUGFIX] Allow STATIC_ROOT to be configured via Environment
- [BUGFIX] Fix bytes/string mismatch with outputting rules
- [BUGFIX] Fix error message when registering a duplicate Service
- [BUGFIX] Fix missing list of exporters on host detail page
- [BUGFIX] Fix typo in view names
- [CHANGE] Bootstrap default admin user when starting Promgen with an empty database
- [CHANGE] Change handling of DEBUG variable. Now requires that a value is set in /path/DEBUG instead of just the file existing
- [CHANGE] CONFIG_DIR renamed to PROMGEN_CONFIG_DIR
- [CHANGE] Temporarily disable typeahead plugin pending refactoring
- [IMPROVEMENT] Added Slack notifier
- [IMPROVEMENT] Ship promtool in docker image
- [IMPROVEMENT] Updates to documentation

## v0.25

- [BUGFIX] Fix formatting on yaml rules file to output as unicode
- [BUGFIX] Minor optimization for admin page
- [BUGFIX] Include missing package data
- [BUGFIX] Fix double slash with exporter path test
- [IMPROVEMENT] Add default project/service label when creating new rule
- [IMPROVEMENT] Show disabled exporters as light grey
- [IMPROVEMENT] Show confirmation when toggling exporter

## v0.24

- [BUGFIX] Minor permissions fix with atomic_write method
- [IMPROVEMENT] Remove special 'default' group and support Site as a parent for shared rules
- [IMPROVEMENT] Add support for Prometheus 2.x rule format (yaml rules)
- [IMPROVEMENT] Fix getting started documentation with Docker
- [BUGFIX] Add test cases for alert manager silence
- [BUGFIX] Switch to Django's builtin LoginRequiredMixin to handle auth
- [CHANGE] remove 'rule_writer' stanza from config and mere into 'prometheus' stanza

```yaml
# These are used for Promgen to automatically trigger a reload on target changes
prometheus:
  url: http://prometheus:9090/
  version: 2
  # Promtool was moved into the prometheus stanza. To skip validation this can
  # be set to the path of the 'true' binary
  promtool: /usr/local/bin/promtool
  # promtool: /usr/bin/true # to disable
  # Output rule configuration to this path
  rules: /etc/prometheus/promgen.rule.yml
  # Or remove .yml for when working with Prometheus 1.x
  # rules: /etc/prometheus/promgen.rule
# The old rule_writer format is now unused and can be deleted
#rule_writer:
#  path: /etc/prometheus/promgen.rule
#  promtool_path: /usr/local/bin/promtool
```

## v0.23

- [BUGFIX] Fix double escape regression
- [BUGFIX] Fix host silence tag on search page
- [IMPROVEMENT] Minor query speedup for Admin pages
- [IMPROVEMENT] Support 'User' notifications. User's can be set as a notification target and Users can configure their own subscriptions from a profile page

## v0.22

- [IMPROVEMENT] Add test button to test exporters from Promgen
- [IMPROVEMENT] Further simplify notifications by deduplicating labels/annotations
- [BUGFIX] Ensure we properly raise Exceptions if a sender fails
- [IMPROVEMENT] Urlize comments in Silence list (for linking to bug tracker)
- [IMPROVEMENT] Add description field to rules so developers can add additional context
- [IMPROVEMENT] Update Django to 1.11

## v0.21

- [BUGFIX] Fix headers for Prometheus Proxy
- [IMPROVEMENT] Add description field to Project and Service for adding additional context information
- [IMPROVEMENT] Add filters to audit log, so that history can be filtered by object
- [IMPROVEMENT] Add owner field to Notifier object for security auditing purposes

## v0.20

- [BUGFIX] Return upstream Prometheus error when proxying requests
- [IMPROVEMENT] Notifications are grouped as they are received from Alert Manager
- [IMPROVEMENT] Refactor Alerts to be rendered mostly client side
- [IMPROVEMENT] Refactor search page to accept searches from Grafana links
- [IMPROVEMENT] Refactored Farm buttons to better indicate local (promgen) or remote

## Rewrite

- Rewrote in Django and Celery

  - Use Django to take advantage of more robust ORM and admin site.
  - Use Celery for writing configuration files to Prometheus nodes. This allows us to decouple the Promgen webui from the Prometheus nodes themselves and gives us better auditing when writing out the configuration files.
  - Support for using Celery to send out notifications instead of blocking a single thread
  - Optionally use Sentry for debugging exceptions from within Promgen
  - Take advantage of Python's setuptools endpoints for easier plugin management

- [IMPROVEMENT] Senders can be set for both Projects and Services
- [IMPROVEMENT] Improved rule editor

  - More easily edit labels and annotations on rules
  - Button to test query against Prometheus to help testing

- [IMPROVEMENT] Shard support. Supports assigning services to different shards for capacity management
- [IMPROVEMENT] Better support for writing sender plugins by using Python's setuptools framework
- [IMPROVEMENT] Blackbox exporter support by adding URLs to Project pages
- [IMPROVEMENT] Support toggling Rules and Exporters
