# 0003 — Image upload

**Status:** accepted and implemented, 2026

## Context

Sellers attach up to three images to a listing. The application runs on a small Fargate task (0.25 vCPU, 0.5 GB). Images can carry personal data: faces, number plates, and the location stored in the file's metadata.

## Decision

1. Images are stored in a private S3 bucket and served through CloudFront with Origin Access Control. The bucket is never public.
2. The browser uploads directly to S3 with a presigned URL. The server only checks that the seller owns the listing and then signs a restricted URL: allowed content types and a maximum size.
3. Before the upload the browser redraws the image on a canvas and encodes it again. This removes the metadata, including the location, and reduces the size.
4. Type, size and count are checked twice: in the browser for the user, and on the server through the conditions of the presigned URL and a count of stored images.

## Options rejected

- **Upload through the application server.** The task would proxy every byte.
- **Image processing on the server.** Too heavy for a 0.25 vCPU task.

## What it costs

- Image handling now lives in client code and has to be tested across browsers.
- Only images of active, undeleted listings are shown to buyers, so the display query depends on the visibility rule of [0002](0002-listing-state-machine-and-derived-expiry.md).
