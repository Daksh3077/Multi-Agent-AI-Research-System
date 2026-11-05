# ResearchMind

A Streamlit research workspace that searches the web, reads a source, writes a report, and reviews the draft. The same four-stage pipeline powers the UI and CLI.

## Run

Use Python 3.11 or later in a virtual environment:

```sh
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set your Mistral and Tavily keys. Never commit the resulting file.

```sh
streamlit run app.py
python pipeline.py
```

The UI can open without keys; research calls require valid provider credentials. The configured model identifier is `mistral-medium-3-5`. Live model listing succeeded, but generation was blocked by Mistral HTTP 429. See `evaluation/LIVE_REPORT.md`.

## Tests

```sh
pip install -r requirements-dev.txt
python -m coverage run --branch --source=app,pipeline,tools,agents -m pytest tests -q --junitxml=test-results.xml
python -m coverage report -m
python -m coverage json -o coverage.json
```

Browser checks use installed Microsoft Edge and a server at port 8521:

```sh
streamlit run app.py --server.port 8521
python tests/browser_check.py
```

See [TEST_REPORT.md](TEST_REPORT.md) for measured results and defensible resume wording, and [ACCURACY_EVALUATION.md](ACCURACY_EVALUATION.md) for the separate factual-accuracy evaluation.

## Behavior and limits

- Completed stages remain visible if a later stage fails. Retrying starts a new investigation.
- Search results are passed intact to the reader. Scraped text is limited to 3,000 characters; pages larger than 1 MB are rejected.
- The scraper accepts public HTTP(S) pages only and does not follow redirects. It rejects credentials, custom ports, private DNS addresses, HTTP errors and binary content.
- DNS checking alone does not eliminate DNS rebinding. A public deployment needs network egress restrictions to block private destinations.
- Provider failures produce a general UI error; diagnostic exceptions go to server logs.
- Reports can still contain incorrect or unsupported claims. The critic reviews the draft without independently verifying its sources; its score is not factual accuracy.
- Tests mock provider outputs. Passing tests and coverage do not demonstrate live research quality.

## Files

- `app.py`: Streamlit UI, progress and retained results
- `pipeline.py`: shared pipeline and CLI
- `agents.py`: LangChain agents, model and prompt chains
- `tools.py`: search and bounded public-page extraction
- `tests/`: pipeline, tools, UI, factory, CLI and browser checks

UI polish follows the approved Unslop direction: an editorial research desk with graphite surfaces, amber emphasis, numbered stages and readable source extracts. Unslop methodology by [Damir Sokolovsky](https://heydamir.design/unslop), CC BY 4.0.

