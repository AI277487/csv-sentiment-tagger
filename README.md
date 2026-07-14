# CSV Sentiment Tagger

A small CLI that tags customer feedback in a CSV file using Claude. For each row it produces a sentiment label, a confidence score, and a one-line reason — all as guaranteed-parseable JSON via structured outputs.



## Demo

Input on the left (`feedback.csv` — just a `text` column). Output on the right (`customer\_sentiment.csv` — text + sentiment + confidence + reason).

!\[Demo](demo.png)

## What it does

* Reads `feedback.csv` (must have a `text` column).
* For every row, calls the Anthropic API (`claude-haiku-4-5`) with a JSON-schema constrained output.
* Writes `customer\_sentiment.csv` with four columns: `text`, `sentiment` (positive / negative / neutral), `confidence` (0.00–1.00), and `reason` (one short sentence).

## Setup

Requires Python 3.10+ and an Anthropic API key.

```bash
pip install anthropic python-dotenv
```

Create a `.env` file in the project root:

```
ANTHROPIC\_API\_KEY=sk-ant-...
```

`.env` is gitignored. Set a monthly spending cap in the Anthropic console before running.

## Usage

Drop your input file next to the script, named `feedback.csv`, then:

```bash
py csv\_project.py
```

The script prints each row and its tag as it goes, and writes `customer\_sentiment.csv` in the same directory.

## How it works

**Structured output.** The API call passes a JSON schema in `output\_config`, forcing the model to return an object with exactly the three fields (`sentiment` as an enum, `confidence` as a number, `reason` as a string). No regex parsing, no "please respond in JSON" prompt hacks — the schema is enforced by the API.

**Retries.** Connection drops and transient server errors (429, 5xx, 529) pause and wait for a keypress before retrying. Fatal errors exit cleanly with the status code.

**Rate pacing.** A 0.5s sleep between rows to stay well under Haiku's rate limit on the free tier.

## Cost

Roughly \~$0.0002 per row on Haiku 4.5 with these short inputs. A 500-row file costs about $0.10.

## Limitations

* English-only feedback (not tested on Hindi/mixed).
* Single-column CSV — the `text` column name is hardcoded.
* Assumes short feedback (one to three sentences). Longer inputs would need chunking.

