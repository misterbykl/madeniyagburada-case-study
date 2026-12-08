# 0004 — Email channel removed, SMS is the only channel

**Status:** accepted, September 2026. Replaces the earlier decision to move seller login and notifications to email.

## Context

An earlier decision had moved notifications to email through Amazon SES and planned login by emailed code. The code was written, including the handling of bounces and complaints and a suppression list. Then:

- SES production access was refused three times, the last time without a stated reason. In the sandbox, mail reaches verified addresses only, so the product had no working email channel.
- Seller login by SMS code had never been removed and was still the live path.

## Decision

1. Email is removed as a product channel. Every automatic message to sellers and to the operator is an SMS.
2. Seller identity stays phone number plus one-time code.
3. An operational recovery path that does not depend on the SMS provider is kept.
4. The SES integration is removed in ordered steps: callers first, then code, then configuration, then the AWS resources.

## Options rejected

- **Keep the email code for a later approval.** Unused code is a maintenance and security surface with no user.
- **A second email provider.** A new integration and a new approval process, for a user base that already logs in by phone.

## What it costs

- Every SMS is billed. Character encoding decides the number of segments, so message texts are written against a segment budget.
- The product depends on a single messaging channel.
- The finished email path, including bounce handling and the suppression list, was deleted.

## What was learned

Removing configuration before the code that reads it causes silent failures. The removal order above exists because of that.
