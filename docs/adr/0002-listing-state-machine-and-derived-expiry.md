# 0002 — Listing state machine and derived expiry

**Status:** accepted, June 2026; extended September 2026

## Context

A listing must not be visible before its fee is confirmed, must drop out when its period ends, and can be rejected by an administrator. In phase 1 the fee is confirmed by hand; in phase 2 a payment webhook will do it.

## Decision

1. A listing has five states: draft, pending payment, active, expired, rejected. Only the listed transitions are allowed; anything else is refused.
2. Exactly one module may write the status. The database repeats the check with a compare-and-set on the previous status.
3. "Expired" is not written by a scheduled job. It is derived from the expiry date on every read, by one pure function that the seller screens, the admin screens and the quota count all share.

## Options rejected

- **A scheduled job that marks expired listings.** It needs a scheduler, a task definition, a role and an alarm for the case where the job silently does not run. Whatever its period, a window remains in which the stored status is wrong, so the derivation is needed anyway.
- **A timer inside the application.** It resets on every deploy and writes twice once there is more than one task.
- **Writing the status lazily on read.** It puts a mutation on a GET path.

## Why

Moving from phase 1 to phase 2 changes one thing only: what triggers the transition from pending payment to active. The derived expiry needs no new AWS resource, has no delay and covers old rows without a backfill.

## What it costs

Every query that asks "is this listing visible now" must use the shared definition. A query that reads the status column alone is wrong, and a test guards against that.
