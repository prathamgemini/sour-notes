# Sour Notes

**Sour Notes is a competitive product research tool that turns negative Google Play reviews into actionable product insights.**

[Try Sour Notes](https://sour-notes.vercel.app/) · [Open a sample report](https://sour-notes.vercel.app/report/f8a9fc03697e9444) · [Explore the benchmark](docs/benchmark.md)

Which complaints do you share with a competitor? Which show up more often in your own reviews?

In a sample of 100 low-rated reviews per app, 33 Prime Video reviews mentioned forced ads compared with 6 for Netflix. Missing content went the other way, with 18 reviews for Netflix and 4 for Prime Video. Each count links back to the reviews behind it.

![Sour Notes comparison of 1,000 Blinkit and 1,000 Zepto reviews with product quality selected](docs/images/comparison.png)

## Compare two apps

1. **Choose two Google Play listings.** Search by name or paste a store link. Pick a country, review period and sample size.
2. **Choose an analysis mode.** Standard works immediately. Advanced accepts a provider and model of your choice.
3. **Inspect the gaps.** Compare the share of reviews in each category, filter by severity and read the original excerpts.
4. **Open Ideas.** Review suggested experiments, decide what to measure and check the supporting evidence. Export a PDF, individual CSV tables or a multi-sheet Excel workbook.

![App search, sampling options, analysis modes and five saved comparisons](docs/images/home.png)

### How the analysis works

| | Standard | Advanced |
|---|---|---|
| Categories | Seven shared categories from 15 industry profiles or a universal fallback | A model proposes seven shared categories from review samples |
| Classification | Weighted phrases, spelling variants, negation checks and selected Hinglish expressions | Batches of up to 20 reviews with source-quote validation |
| Provider | No API key or model calls | DeepSeek, Gemini, Anthropic, Groq, Qwen or OpenAI |
| Cost | No model fees | Your provider's API rates apply |

By default, Sour Notes randomly selects up to 100 reviews per app from the last 30 days. Eligible reviews have 1–3 stars and at least 15 characters. The sample comes from the reviews the collector can reach within its scan limit. It can be smaller than requested. The percentages describe the sampled reviews, not all customers.

Each review gets one primary label. **General feedback** covers broad reactions without a clear issue. **Unclassified** keeps possible issues that did not fit the categories visible for inspection. Neither group contributes to Ideas rankings. High-severity complaints count twice when ranking topics.

Advanced can fall back to local rules when a provider response fails validation. Check the report's Method tab for details. Suggestions are hypotheses to investigate.

![An expanded Netflix experiment in Ideas showing a test, a metric and supporting excerpts](docs/images/ideas.png)

## How well does Standard work?

The development benchmark covered **5,000 reviews across 32 apps**, including one comparison for each industry and one for the universal fallback.

| Metric | Result |
|---|---:|
| Reviews assigned to a specific complaint | 3,399 / 5,000 (68.0%) |
| Agreement with saved reference labels | 3,088 / 5,000 (61.8%) |
| Same complaint when Standard chose a specific label | 2,174 / 3,399 (64.0%) |

The reference labels come from earlier analyses and DeepSeek comparisons. Agreement includes shared residual labels. Some of these reviews informed the rules, so the figures do not establish accuracy on new apps. The [full breakdown](docs/benchmark.md) includes every comparison, the scoring method and a separate check on reserved reviews.

## Run locally

Tested with Python 3.12. Google Play access requires an internet connection. No database, Node.js installation or API key is needed for Standard.

Clone the repository or download and extract the ZIP from GitHub. Open a terminal in the folder containing `requirements.txt`.

```sh
python -m venv .venv
```

Activate the environment in PowerShell with `.\.venv\Scripts\Activate.ps1` or on macOS and Linux with `source .venv/bin/activate`.

```sh
python -m pip install -r requirements.txt
python -m flask --app api.index run
```

Open [localhost:5000](http://127.0.0.1:5000/). To run the offline tests, use `python -m unittest discover` in the activated environment. Provider tests use simulated responses.

## Data and API keys

- Standard fetches Google Play data through the server. Review classification runs in Python.
- Advanced sends your key to the server running Sour Notes, which forwards API requests to your chosen provider. The provider receives app details and review content. To keep the key off the hosted service, run your own copy locally.
- The app uses the key for the comparison and does not write it to a report or database. Avoid logging request bodies. Check provider pricing and retention settings before using Advanced.
- The latest report lives in the current browser tab's session storage. Export it before closing the tab. Exports can contain text that reviewers made public, so inspect them before sharing.
- The five demo links open reports on the hosted site. The repository excludes raw review datasets, historical model responses, private reports and deployment credentials.

## Code map

| File | Responsibility |
|---|---|
| [api/index.py](api/index.py) | Flask routes, input checks and streamed progress |
| [studio.py](studio.py) | Store lookup, sampling and comparison workflow |
| [free_engine.py](free_engine.py) and [free_profiles.py](free_profiles.py) | Industry detection, language normalization and scoring |
| [providers.py](providers.py) and [batch_ai.py](batch_ai.py) | Provider clients, batch classification and quote checks |
| [roadmap_ai.py](roadmap_ai.py) | Evidence selection and experiment suggestions for Ideas |
| [studio.html](studio.html) and [comparison.html](comparison.html) | Search, reports, filters and exports |

For Vercel, import the repository at its root. [vercel.json](vercel.json) routes requests to the Python entry point. The collector uses an unofficial Google Play scraper, so listing changes, regional availability, rate limits and deployment timeouts can affect a run.
