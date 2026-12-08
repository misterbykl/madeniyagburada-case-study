# 0005 — Where to cache public pages

**Status:** accepted, October 2026

## Context

Before launch every public request rendered on the server and queried the database. The cost has two parts: the database (`db.t4g.micro`, one search query with several joins, trigram matching and JSONB filters) and the task's CPU (0.25 vCPU). There was no measured profile, because the site was behind an access gate with almost no traffic.

## Options

| | A. Data cache in the application (chosen) | B. Full-page cache in Next.js | C. CloudFront in front of the ALB |
| --- | --- | --- | --- |
| Reduces database load | yes | yes | yes |
| Reduces rendering CPU | no | yes | yes |
| Works for search pages with query parameters | yes | no | partly |
| Effect on the content security policy | none | the policy must be relaxed on cached routes | needs its own design |
| Compatible with a staged, gated launch | yes | yes | no |
| New AWS resources | none | none | distribution, certificate, DNS |
| Roll back | a configuration change, minutes | revert, build and deploy | slowest |
| Worst case if done wrong | stale data for one cache lifetime | broken pages for some users | a page served to the wrong audience |

## Decision

1. Cache query results in the application. Pages stay dynamic, so the content security policy and the request pipeline do not change.
2. A full-page cache for two routes is a second step, taken only if measurements show that rendering CPU is the bottleneck.
3. CloudFront in front of the ALB is deferred, with written conditions for reopening it.

## Why

The database is probably the bottleneck, and option A protects the most expensive resource with the smallest change. That is an assumption, so the next step is tied to measurement.

## What it costs

- The cache lives inside the process. The service must run as exactly one task, and that constraint is asserted in an infrastructure test.
- Data can be stale for up to one cache lifetime.

## Afterwards

Production has confirmed the assumption so far: database CPU stays low in normal traffic.
