---
id: "001"
title: Role routing and delegation
status: draft
allowed_paths:
  - orchestration/**
  - personal.py
  - tests/test_role_routing.py
---

# 001 Role routing and delegation

## Goal

The operator can submit a goal to a coordinator. A coordinator or lead worker can delegate a bounded task to an allowed role. A named model profile determines the endpoint, model ID, context and output limits, timeout, and permitted fallback. The operator can inspect the plan, child runs, their results, and the model used for each step.

## Non-goals

This first slice uses synthetic local tasks. Vault writes, live integrations, external messaging, and scheduled unattended execution have separate authorization and acceptance criteria.

## Interfaces

- **Role profile:** name, provider profile, allowed child roles, tools, delegation depth, and token and time budgets.
- **Provider profile:** endpoint, served model ID, context and output limits, timeout, data policy, and optional fallback name. Secrets resolve from the local environment.
- **Task:** parent run, objective, permitted inputs, expected artifact, and completion criteria. Persist status before dispatch. Give retryable work a stable ID.
- **Result:** run ID, output artifact reference, supporting evidence, status, and errors. The coordinator checks the result against the task before accepting it.

Start on this laptop with Qwen as coordinator and reviewer. Gemma can handle a lead worker or drafting task. Liquid can classify short inputs. Run one local inference job at a time to fit the GPU. Let the operator change role profiles before a run.

## Invariants touched

[I1, I2, I4, I6, I7, I9, and I10](../PRINCIPLES.md) apply to run records, delegation, and provider calls. A model-generated request supplies task data. The orchestrator validates the role and tool allowlist, remaining budget, and fallback policy in code.

## Acceptance tests

- `test_profiles_route_coordinator_and_child_to_distinct_models` records the actual model for each step.
- `test_delegation_rejects_disallowed_role_and_budget_overrun` leaves child work unstarted.
- `test_restricted_task_stays_local_on_provider_failure` reports a blocked result when the allowed local provider is unavailable.
- `test_resume_reuses_completed_child_and_keeps_terminal_events` runs a local fixture twice against the same durable queue.
- `test_ledger_failure_blocks_dispatch` proves the worker does not run when its start event cannot be committed.

Run the repository gate and capture one synthetic coordinator → worker → reviewer run through the terminal interface. Record the outcome and model IDs in the log.
