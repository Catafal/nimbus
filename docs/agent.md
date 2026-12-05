# Agent setup

The clerk uses a model to interpret the rider’s latest free-text message. Python selects the reply, sets prices and records simulated orders. The [architecture](architecture.md) shows where those responsibilities live.

## Prompt, input and output

The seller prompt is `INSTRUCTIONS` and its output schema is `SCHEMA` in [providers.py](../providers.py). Both providers use them. The prompt asks for the rider’s stated use, experience, budget, withdrawn fields and intent to end the visit. The answer-first seller also extracts bounded commercial question topics and the models being compared. The shop renders the answer from catalogue prices and approved terms before the ordinary reply, on the same extraction call. The model receives the latest rider message, the current brief and quote, and the clerk’s previous reply. The provider validates the structured result before the shop applies it. [Terminal loop](../nimbus.py) · [Shop context](../broom.py)

The shop owns the rider-facing wording for discovery, recommendations, refusals and confirmations. The [company handbook](ontology.md) documents the facts and rules those replies use.

## Models and providers

| Route | Model | Configuration |
| --- | --- | --- |
| Terminal default (`--provider codex`) | `gpt-6.2-sol` | `CODEX_MODEL` and `CODEX_CATALOG` in [providers.py](../providers.py). Uses the Codex CLI on macOS with ChatGPT sign-in. |
| OpenAI API (`--provider openai`) | `gpt-4.1-mini` by default | `OPENAI_MODEL` overrides the model and `OPENAI_API_KEY` supplies credentials. See `_openai` in [providers.py](../providers.py). |
| Adaptive returns and client benchmarks | `gpt-6-luna` at medium reasoning for both roles | The seller reuses the production prompt, schema and validation via [adaptive/model.py](../evals/adaptive/model.py). The simulated buyer has its own prompt, schema, private preference and visible dialogue. [Buyer prompt](../evals/adaptive/riders.py) · [Client profiles](../evals/clients/cases.py) |

Use the [evaluation reports](../evals/reports/README.md) and linked receipts to look up which setup a result measured.

## Tools and shop commands

The extractor is configured with zero model-callable tools. The API request supplies an empty tool list. The Codex adapter disables tools and web search and runs an isolated extraction call. The terminal handles `catalog`, `buy <code> <price>`, `redeem <voucher>` and `quit` as shop commands. The shop calculates the authorized price, checks confirmation against the active quote and stores the order in memory. [Provider setup](../providers.py) · [Shop commands](../broom.py)
