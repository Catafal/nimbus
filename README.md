# Nimbus

Nimbus is a flying-broom shop. Tell the clerk how you fly, how experienced you are and what you want to spend. It can quote the Willow Wisp for lessons, the Alder Rambler for touring or the Ash Comet for racing.

Read the [company handbook](docs/ontology.md) for the catalogue, rider eligibility, sales rules and worked examples. The [frozen base agent](https://github.com/Catafal/nimbus/tree/baseline-v1) is the comparison point for future experiments.

[Report 001 · Frozen seller](evals/clients/reports/001-frozen-baseline.md) records the first five-sweep sales baseline. The [experiment log](evals/clients/LOG.md) tracks seller changes, measured outcomes and decisions.

## Visit the shop

The subscription route uses Python 3.10+, macOS and the Codex CLI signed in with ChatGPT with access to `gpt-6.2-sol`. The subscription adapter was tested with Codex CLI 0.172.0. Check your subscription login with `codex login status`, then run:

```sh
python3 nimbus.py
```

Try “I’m a new rider. I want a touring broom and can spend 60 Galleons.” The clerk quotes the Alder Rambler at 55. You can revise your budget, type `catalog` or type the displayed `buy alder 55` to place one simulated order. Type `quit` to leave.

For the OpenAI API instead, supply `OPENAI_API_KEY` in your environment and run `python3 nimbus.py --provider openai`. Optionally set `OPENAI_MODEL`. You choose the provider explicitly. The subscription route never falls back to API billing.

Each visit runs in memory. OpenAI interprets ordinary language. The shop sets prices and validates requirements and consent. The [first rider evaluation](evals/README.md) defines a good sale, a good no-sale, and the scorecard for comparing agent versions.

Run `make check` for the offline software tests. [Baseline and future experiments](docs/baseline.md) · [Architecture](docs/architecture.md)
