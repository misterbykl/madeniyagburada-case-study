# 0001 — Product specifications in JSONB

**Status:** accepted, June 2026

## Context

Technical specifications of lubricants differ completely per product group. Engine oil has an SAE viscosity grade and manufacturer approvals; grease has an NLGI consistency class; hydraulic oil has an ISO viscosity grade. Fixed columns would mean either one wide table that is mostly empty or one table per product group.

## Decision

`Product.specs` is a single JSONB column whose shape depends on the product group. The keys that buyers filter on carry a GIN index. Filter queries read through a view per product group, not from the table directly.

## Options rejected

- **Fixed columns in one table.** Mostly NULL, and every new product group is a migration.
- **One table per product group.** Search across groups becomes a union over many tables.

## Why

I had used the same pattern before, for device messages of varying shape stored in PostgreSQL, and it held up in production. The schema stays flexible and filtering stays fast.

## What it costs

- JSONB queries need more care than queries on fixed columns.
- Spelling must be controlled. `15W40` and `15W-40` would be two different values, so the allowed keys and values live in one constants file, and the seed, the admin screens and the filters all read from it.
