# Nimbus

Nimbus is a flying-broom shop. Tell the clerk how you fly, how experienced you are and what you want to spend. It can quote the Willow Wisp for lessons, the Alder Rambler for touring or the Ash Comet for racing.

[Repo guide](docs/README.md) · [Changelog](CHANGELOG.md) · [Agent setup](docs/agent.md) · [Evaluations](evals/README.md) · [Reports and experiments](evals/reports/README.md) · [Roadmap](docs/roadmap.md)

## The seller I held back

G02 earned 65.9% more simulated revenue per visit across 64 unseen contexts. One buyer still booked without permission. We kept answer-first as the incumbent and traced the failure to the checkout. The three-page case study shows the independent test, three earlier changes that split across cohorts, and the final checkout repair. The [nomination report](evals/intent/REPORT.md) explains how G02 qualified for validation.

[![Nimbus dashboard with the independent test, seller experiments and checkout repair](docs/demo/dashboard-preview.png)](docs/demo/dashboard.html)

[Open the interactive dashboard](docs/demo/dashboard.html) · [Read the PDF](docs/demo/nimbus-field-notes.pdf) · [Why the demo is frozen](docs/decisions.md#demo-freeze) · [Browse every run](evals/reports/README.md)

Download the dashboard HTML and open it offline. **Buyer receipts** plays each recorded conversation in two synthetic voices and can jump to the decision turn. **Run history** charts earned Galleons per visit and same-run gains by seller, explains the fixed coach and GEPA-inspired search, and indexes every ledger entry. Playback uses embedded audio.

For the demo build, `python3 docs/demo/dashboard_data.py --check` reconciles the embedded results and voice transcript fingerprints with the frozen evidence. To regenerate audio, run `docs/demo/dashboard_voice.py MODEL VOICES calls.json` with Python, Kokoro-ONNX 0.5.0, its [v1.0 model and voice pack](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0), SoundFile and FFmpeg. Use `python3 docs/demo/dashboard_data.py --voice-asset calls.json` to embed the result.

## Visit the shop

The subscription route uses Python 3.10+, macOS and the Codex CLI signed in with ChatGPT with access to `gpt-6.2-sol`. The subscription adapter was tested with Codex CLI 0.172.0. Check your subscription login with `codex login status`, then run:

```sh
python3 nimbus.py
```

Try “I’m a new rider. I want a touring broom and can spend 60 Galleons.” The clerk quotes the Alder Rambler at 55. You can revise your budget, type `catalog` or type the displayed `buy alder 55` to place one simulated order. Type `quit` to leave.

For the OpenAI API instead, supply `OPENAI_API_KEY` in your environment and run `python3 nimbus.py --provider openai`. Optionally set `OPENAI_MODEL`. You choose the provider explicitly. The subscription route never falls back to API billing.

Each visit runs in memory. The model interprets ordinary language. The shop sets prices and validates requirements and consent. See the [company handbook](docs/ontology.md) for the catalogue and sales rules.

Run `make check` for the offline tests. The [original baseline report](evals/clients/reports/001-frozen-baseline.md) records five visits per client with the [frozen seller](https://github.com/Catafal/nimbus/tree/baseline-v1).

The [catalogue-only commercial scorecard](evals/clients/ROUNDS.md) tracks earned Galleons per scheduled visit and the conversion, walkaway and booking measures for every round. [Question-first experiment](evals/clients/reports/002-question-first.md).

The current shop supports request-only lesson discounts and guild vouchers. The [discount policy](docs/ontology.md#discount-policy-v1) gives the eligible prices for every model. The [discount benchmark](evals/negotiation/README.md) compares both seller strategies on forty clients.
