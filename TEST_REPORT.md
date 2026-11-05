# ResearchMind verification

Date: 2026-11-06 (Asia/Calcutta).

Source: https://github.com/Daksh3077/Multi-Agent-AI-Research-System
Baseline commit: 5ceee267ec85ff397df43c45e30252514684d731.
Changes and verification evidence were prepared from this baseline in a separate local source snapshot.

## Measured results

| Measurement | Result | Scope |
| --- | ---: | --- |
| Automated pytest cases | 52 passed, 0 failed | Includes 49 application cases and 3 evaluation-harness cases; provider outputs mocked |
| Statement coverage | 170/170, 100% | app.py, pipeline.py, tools.py, agents.py |
| Branch coverage | 51/54, 94.4% | Same four application modules |
| Combined coverage | 98.66% | Coverage.py line-and-branch denominator; displayed as 99% |
| Browser checks | 5 passed | Desktop load, blank-input validation, primary-button contrast, mobile overflow, JavaScript errors |
| Primary button text contrast | 11.54:1 | Computed foreground/background colors in Edge |
| Application source lines | 698 → 327 (53.2% fewer) | Four .py modules, including CSS/blank lines; excludes new tests/docs/config |
| Direct runtime dependency declarations | 18 → 7 | Transitive dependencies may still be installed |
| Live answer accuracy | Not measured | Credentials verified; Mistral generation blocked by HTTP 429 |

Evidence: test-results.xml, coverage.json, code-metrics.json and browser-results.json.
The successful full suite took 9.73 seconds on this workstation. This is test execution time, not model latency or a performance benchmark.

## What the tests establish

- Input validation, four-stage ordering, result-key compatibility, complete search-context forwarding, text/content-block normalization, empty-output rejection and saved progress after stage failures.
- Search formatting and result limits, private-address rejection, malformed URL rejection, HTML cleanup, text/body limits, HTTP errors, redirects, unsupported content and timeouts.
- Streamlit startup without credentials, blank-input feedback, complete mocked research, rerun persistence, failure/retry behavior and plain-text rendering of untrusted source output.
- Construction of actual LangChain agents and prompt chains using placeholder credentials, without provider requests.
- CLI output through all four stages using mocked providers.

Three unexercised branches are partial-result display paths in the Streamlit UI. This is not an exhaustive test suite, accessibility audit, penetration test, load test or evidence of production reliability.

## Changes

Unslop: removed gradient surfaces, orange glows, decorative emoji, tiny tracked uppercase labels and invalid cross-widget HTML wrappers. Retained topic input, examples, stages, sources, report, review and download. Added native containers, a serif report-oriented heading, visible keyboard focus, quieter surfaces and legible numbered stages. The report/source content supplies visual detail; no generated images were needed.

Ponytail: replaced duplicated UI/CLI orchestration with one yielding pipeline; removed unused dependency declarations and dead state/rendering code. Added only the tests and validation needed for the changed behavior.

Reliability: removed the reader's 800-character search cutoff, preserved completed stages on failure, normalized agent text blocks, rejected empty report/review output, and kept source output out of unsafe HTML.

## Resume wording

“Refactored a four-stage AI research assistant, reducing application source by 53% and adding 52 automated test cases with 100% statement and 94.4% branch coverage.”

If space allows: “Validated desktop/mobile UI behavior with five browser checks.”

Do not write “100% accurate,” “99% research accuracy,” or treat the critic score as accuracy. Test coverage and test pass rate describe software execution, not factual correctness. Describe the tests as using mocked external providers when asked in an interview.

## Remaining limits

Mistral model listing and one live Tavily search succeeded. Ten pipeline attempts and two minimal generation probes returned Mistral HTTP 429 (rate_limited, code 1300); no reports were produced. Report factuality, citation support, search quality, cost and successful end-to-end latency remain unmeasured. See evaluation/LIVE_REPORT.md and ACCURACY_EVALUATION.md.

The scraper's DNS precheck reduces private-network exposure but has a DNS rebinding race; enforce private-destination blocking at the network layer before public hosting. Redirects are intentionally rejected and may reduce source-reading success.

Unslop methodology: Damir Sokolovsky, https://heydamir.design/unslop (CC BY 4.0).
