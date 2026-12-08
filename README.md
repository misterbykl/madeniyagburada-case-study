# madeniyagburada.com — case study

A multi-vendor B2B marketplace for industrial lubricants in Türkiye, live at [madeniyagburada.com](https://madeniyagburada.com) since 19 October 2026. I designed, built and operate it as the only engineer: application, data model, AWS infrastructure and the launch.

**The source code is private.** This repository documents the architecture, the decisions behind it and what the system measured in production. It contains no application code.

![Architecture: requests pass AWS WAF and an Application Load Balancer to one AWS Fargate task, which reads an Amazon RDS PostgreSQL database; images are stored in Amazon S3 and served by Amazon CloudFront](docs/architecture.svg)

1. Buyers and sellers reach the site through AWS WAF, attached to the load balancer.
2. The Application Load Balancer terminates TLS and forwards to one AWS Fargate task that runs the Next.js application. The task starts from an image in Amazon ECR and reads its secrets from Parameter Store.
3. The task reads and writes one Amazon RDS PostgreSQL instance in isolated subnets.
4. For an image upload the task only signs a restricted address; the browser uploads to the private Amazon S3 bucket directly.
5. Images are served by Amazon CloudFront, the only reader of the bucket.
6. Login codes and notifications leave as text messages through an external provider.
7. The operator reaches the database through AWS Systems Manager port forwarding and a bastion. No database port is open to the internet.

## What it is

- **Product.** Sellers list lubricants against a central catalogue (56 brands, 26 product groups). Buyers search and filter without an account and contact the seller directly. Phase 1 has no on-site payment; phase 2 adds cart, payment and split payouts.
- **My role.** Technical delivery, end to end. Seller relations and business operations belong to the business owner.
- **State.** In production since 2026-10-19. I monitor it at regular intervals; the measurements are below.

## What was built

| Layer | Choice |
| --- | --- |
| Application | Next.js 16 (App Router, server-side rendered), TypeScript |
| Data | PostgreSQL 16, Prisma, 16 models, 16 migrations; product specifications in JSONB with a GIN index, search with `pg_trgm` |
| Compute | ECS Fargate, one ARM64 task, 0.25 vCPU / 0.5 GB, behind an ALB with AWS WAF |
| Storage | Private S3 bucket, CloudFront with Origin Access Control, direct browser upload through presigned URLs |
| Network | One VPC, no NAT gateway, database in isolated subnets, operator access through SSM port forwarding only |
| Infrastructure as code | AWS CDK v2 in Python: four stacks (network, storage, data, app), cdk-nag on every synth, 154 infrastructure tests |
| Quality gates | 188 application test files (Vitest, against a real PostgreSQL in CI), lint, type check, secret scan |
| Region | `eu-central-1` |

## What production measured

Periodic measurements since launch, taken with a read-only script from CloudWatch and the logs.

| Window ending | Average response | WAF blocked | RDS CPU, max | Unplanned restarts |
| --- | --- | --- | --- | --- |
| 2026-10-22 (48 h) | 69 ms | 16.1% | 9.0% | none |
| 2026-10-29 (168 h) | 454 ms | 57.9% | 8.7% | none |
| 2026-11-17 (266 h) | 77 ms | 80.0% | 49.9% (one minute) | none |

- **The 454 ms average is misleading, and the record says so.** In that window the median was 12 ms and the 90th percentile 377 ms. The average was pulled up by automated scans that lasted one or two minutes each.
- **Capacity was measured on the live task**, and that measurement is the basis for the scaling thresholds.
- One task replacement happened outside a deploy, on 2026-11-05. It was a Fargate platform replacement and caused no downtime.

## Decisions

33 architecture decision records were written during the build, each before the code it governs. Seven are summarised here in English. Each one lists the options that were rejected and what the decision costs.

| Decision | Chosen | Main reason |
| --- | --- | --- |
| [0001](docs/adr/0001-product-specifications-in-jsonb.md) Product specifications | One JSONB column with a GIN index, read through views | Specifications differ completely per product group; a new group needs no migration |
| [0002](docs/adr/0002-listing-state-machine-and-derived-expiry.md) Listing lifecycle | A state machine in one module; expiry derived at read time, no scheduled job | A job always leaves a window in which the stored status is wrong |
| [0003](docs/adr/0003-image-upload.md) Image upload | Direct browser upload to S3, re-encoded in the browser | A 0.25 vCPU task should not process images; re-encoding removes location metadata |
| [0004](docs/adr/0004-email-channel-removed.md) Notifications | Email removed, SMS is the only channel | SES production access was refused three times; working code was deleted instead of kept |
| [0005](docs/adr/0005-caching-layer.md) Caching | Cache at the data layer; CloudFront in front of the ALB deferred | The database is the likely bottleneck, and this option leaves the content security policy and the staged launch untouched |
| [0006](docs/adr/0006-infrastructure-as-code.md) Infrastructure as code | AWS CDK; Terraform rejected | One cloud, same toolchain as the tests, automatic rollback |
| [0007](docs/adr/0007-region.md) Region | `eu-central-1` | Continuity, and the privacy notice already names this region |

## What went wrong

- **A written goal pointed at the wrong tool.** The project notes said "Terraform, for AWS certification practice". AWS certifications do not cover Terraform. The contradiction was noticed only when the infrastructure was about to be written ([0006](docs/adr/0006-infrastructure-as-code.md)).
- **An email system was built and then deleted.** Login by email, bounce and complaint handling and a suppression list were all implemented. SES production access was refused three times, so none of it could serve real users. All of it was removed ([0004](docs/adr/0004-email-channel-removed.md)).
- **Notifications reported success and were not delivered.** After launch the SMS provider returned a success code while nothing arrived. A success code from a provider is not a delivery.
- **The CDK language was changed one day in.** TypeScript was chosen first, then replaced by Python before the first deploy. The switch was proven safe by comparing the synthesized templates: they were byte for byte the same ([0006](docs/adr/0006-infrastructure-as-code.md)).

## How it was built

The project was built with an agent-assisted loop: specification, plan, implementation, tests, review, release. Each step has a written artefact, and each architecture decision was approved by a person before any code was written for it. The decisions in this repository are mine; the loop is how they were carried out quickly and with tests.

## Limits

- One task and one database instance in a single availability zone. This is a deliberate choice for the current load, not a high-availability design.
- The in-process cache ties the service to one task. Scaling out needs a shared cache first ([0005](docs/adr/0005-caching-layer.md)).
- Drift detection is weaker with CloudFormation than with Terraform. That cost was accepted in writing ([0006](docs/adr/0006-infrastructure-as-code.md)).

## Repository layout

| Path | Content |
| --- | --- |
| `docs/adr/` | Seven decision records, summarised in English |
| `docs/architecture.svg` | The diagram above, drawn by `python3 scripts/make_architecture.py` |
| `docs/aws-icons/` | The AWS Architecture Icons used in the diagram, with a note on where they come from |

## Contact

Emre Baykal · [emrebaykal.io](https://emrebaykal.io) · [hello@emrebaykal.io](mailto:hello@emrebaykal.io)
