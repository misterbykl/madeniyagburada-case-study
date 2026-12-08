# 0007 — Region: eu-central-1

**Status:** proposed with the infrastructure rebuild, October 2026; the stacks are deployed in this region

## Context

Rebuilding the infrastructure in a new account was a chance to choose the region again. The users are in Türkiye. The region is the most expensive decision to reverse: the database and the bucket are regional, so moving means a new installation and a data migration.

## Decision

All resources are created in `eu-central-1`. Every stack states the account and region explicitly.

## Why

1. **Continuity.** The previous environment ran there, and the new one is a behavioural copy.
2. **The privacy notice does not change.** It names this region for the transfer of data abroad. Another region would need new legal text and new consent from existing sellers.
3. **Service coverage.** Every service the project uses is in use there today.
4. **Certificate.** The TLS certificate was already issued in this region.

## Option deferred: Istanbul Local Zone

It would reduce latency, and "the data is in Türkiye" has commercial value. It was deferred on the reported ground that it lacked the managed database and Fargate.

The record states that this ground was not verified in this project: Local Zone coverage grows over time, and a decision should not rest on remembered information. Reading the current feature table is written down as the condition for reopening the decision.

Independent of coverage, a Local Zone depends on a parent region and is a single zone, so the architecture would be split in two.
