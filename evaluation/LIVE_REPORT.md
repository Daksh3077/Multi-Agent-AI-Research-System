# Live evaluation: provider-blocked

Date: 2026-11-06 (Asia/Calcutta).

Credentials were read directly from the user-specified .env file. They were not copied into the project or stored in evaluation output.

## Preflight

- Mistral model listing: HTTP 200; configured model mistral-medium-3-5 present.
- Tavily: HTTP 200; one real search returned a result.
- Model listing does not establish that completion requests can succeed.

## Frozen evaluation design

cases.json was written before any reports were generated: 20 prompts about 10 original AI papers, with 40 factual checkpoints checked against their arXiv abstracts. Each case records its reference URL and expected facts.

This is a hand-selected technical convenience sample, not a representative or independent human-labelled benchmark. Two prompts per paper are correlated. Intended scoring was agent-reviewed expected-fact coverage, not a complete audit of every generated claim and not the app's critic score.

The questions and four application module hashes were frozen in run-manifest.json. No prompts or application code were changed during this run.

## Observed outcome

- Planned: 20 pipeline attempts.
- Attempted: 10.
- Completed: 0 of 10 attempts.
- All 10 returned HTTP 429 before any stage output.
- The batch was stopped; the remaining 10 prompts were not attempted.
- Two separate single-request diagnostic probes, each limited to five output tokens, also returned HTTP 429.
- The second probe followed a cooldown with no running batch.
- Mistral response: type rate_limited, code 1300; no Retry-After header.

These are availability failures, not incorrect answers. Factual accuracy is undefined because there are no reports to grade. Do not report 0% factual accuracy or count the 40 checkpoints as failed factual answers.

The provider did not identify the specific exhausted limit. Mistral documents per-model token-per-minute and request-per-second limits in its [usage and limits documentation](https://docs.mistral.ai/admin/billing-usage/usage-limits). Check the account's API Limits and billing/usage settings; the error alone does not establish that credits are exhausted.

## Evidence

- ../live-preflight.json
- run-manifest.json
- results/*.json (10 attempts; safe status and exception type only)
- provider-diagnostic.json
- provider-diagnostic-after-cooldown.json

The harness now stops scheduling further attempts on HTTP 429, with at most two already-running requests. Three harness tests validate the reference-set shape, safe error recording and stopping later attempts.

## Resume use

Use the measured software-test and coverage numbers from ../TEST_REPORT.md. Do not add a factual-accuracy percentage yet.

Once completion access is restored, retain this blocked run as historical evidence and start a separately labelled run. Do not silently replace failed attempts or combine measurements from different models.
