# Factual accuracy evaluation — blocked by provider rate limit

No accuracy percentage has been measured. Credentials were supplied and accepted, but live generation returned Mistral HTTP 429. See evaluation/LIVE_REPORT.md. The automated test fixtures are deliberately synthetic and must not be used as an accuracy benchmark.

## Before running

Set MISTRAL_API_KEY and TAVILY_API_KEY in the project's local .env file. Do not put keys in reports, prompts, logs, Git or chat. Confirm the model identifier is available to your account.

Freeze the code version, model identifier, temperature, date and evaluation prompts before seeing generated answers. Use a held-out set of at least 20 research topics relevant to the intended users, including straightforward facts, comparisons, ambiguous questions and questions with insufficient evidence. Do not tune prompts using this held-out set.

For each topic, independently write 3–5 expected factual points with authoritative source URLs and supporting quotations before running ResearchMind. This is the reference set; a model's self-review is not a substitute. Keep any calibration topics separate.

## Run and preserve evidence

Run each topic once through the CLI or UI. Save the exact topic, search output, source extract, report, feedback, elapsed time, failures and model identifier. Include failures in the denominator instead of silently rerunning until the result succeeds.

Have a human reviewer split each report into externally checkable factual claims. Check every claim against independent authoritative evidence and mark it correct, incorrect or unverifiable. Record the supporting source and quotation. Mark each citation supported or unsupported separately; a reachable link alone does not establish support.

Score all reports with the same rubric. If possible, have a second reviewer independently score a subset and reconcile disagreements. Do not treat absence of an expected point as a false generated claim; measure completeness separately.

## Report distinct metrics

- Supported factual-claim rate = independently verified correct claims / all checkable claims. Treat unverifiable claims as not verified; show their count separately.
- Expected-point recall = correctly covered reference points / all expected reference points.
- Citation support rate = cited claims actually supported by their cited sources / all cited checkable claims.
- Completion rate = completed reports / all attempted topics.
- Median and p95 latency = elapsed times for the declared attempt set, reporting failures and sample size.

Publish raw counts with every percentage, the number of topics and claims, the frozen prompts, reference evidence, grader rubric and limitations. A small convenience sample supports only a scoped evaluation claim, not general accuracy.

Resume template, only after measurement:

“Evaluated ResearchMind on N held-out research topics, verifying X/Y factual claims (Z%) against independently checked sources.”

Replace N, X, Y and Z with recorded results. Until then, use the software-testing wording in TEST_REPORT.md.
