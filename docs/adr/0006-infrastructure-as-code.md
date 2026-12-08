# 0006 — AWS CDK, not Terraform

**Status:** accepted, October 2026

## Context

The infrastructure had to be rebuilt in a new AWS account. A detailed Terraform plan already existed. No infrastructure file had been written and no resource created, so changing the tool cost nothing on that day.

## Decision

The infrastructure is written in AWS CDK v2. Terraform, OpenTofu and plain CloudFormation were rejected.

## Why

1. **The stated goal did not match the tool.** The project notes said "Terraform, for AWS certification practice". AWS certifications cover CloudFormation and CDK, not Terraform.
2. **One cloud.** Terraform's main strength is breadth of providers. This platform has no plan to leave AWS.
3. **The infrastructure joins the existing tests.** Operational constraints such as "exactly one task" become assertions in a test instead of comments.
4. **Licence.** CDK is Apache-2.0. The project prefers permissive open-source licences.
5. **Rollback.** CloudFormation rolls back a failed update by itself. With one operator who is also learning the tool, that matters.

## What it costs

Drift detection is weaker. Terraform compares every resource on every plan; CloudFormation drift detection does not support every resource type and must be started on purpose. This was accepted in writing.

## Language change: TypeScript to Python

TypeScript was chosen first, to match the application. One day later, before the first deploy, the language was changed to Python so that the code could be read and maintained by the person who owns it.

The change was proven safe mechanically. In CDK, logical IDs come from the construct tree, not from the language. The template synthesized from TypeScript was saved, and the Python version, written with the same construct IDs in the same order, produced a template that was byte for byte the same. The reviewed `cdk diff` stayed valid.

## Guards

- A type check runs before every synth, diff and deploy.
- cdk-nag runs on every synth. A rule can be acknowledged only on a single resource, with a reason.
- A test locks the logical IDs: a changed ID would make CloudFormation delete and recreate the resource.
- A test fails if the account number appears anywhere outside the one configuration file.
