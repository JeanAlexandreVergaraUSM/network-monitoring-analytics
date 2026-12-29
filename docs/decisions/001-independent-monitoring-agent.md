# ADR 001: Independent Monitoring Agent

## Status

Accepted.

## Context

Network measurements must continue even when the API or
dashboard is unavailable.

## Decision

The monitoring agent will run independently from the web API.

## Consequences

- Monitoring does not depend on the frontend.
- Network permissions can be isolated.
- Components can be tested independently.
- Future distributed monitoring is easier to implement.
- Multiple processes must be managed during deployment.
