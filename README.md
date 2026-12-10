# Nimbus

Nimbus is a flying-broom shop. Tell the clerk how you fly, how experienced you are and what you want to spend. It can quote the Willow Wisp for lessons, the Alder Rambler for touring or the Ash Comet for racing.

[![A flying broom and four colorful cards above the Nimbus field notes title](docs/demo/dashboard-preview.png)](docs/demo/dashboard.html)

## The seller I held back

G02 scored 65.9% higher than answer-first on earned Galleons per visit across 64 previously unseen simulated purchasing contexts. In one visit, the buyer explicitly confirmed a 55 G order and checkout accepted it even though the buyer lacked purchase authority. I kept answer-first as the incumbent and traced the failure to checkout. The dashboard follows the independent test, three earlier changes that split across cohorts, and the checkout repair. [Confirmation report](evals/confirm/REPORT.md) · [Freeze decision](docs/decisions.md#demo-freeze)

**Open the interactive dashboard offline.** Open [dashboard.html](docs/demo/dashboard.html) on GitHub, click **Download raw file** (the down-arrow button), and open the downloaded file in your browser. The charts, receipts, and audio are embedded in that file.

**Buyer receipts** lets you replay each recorded conversation in two synthetic voices and jump to the decision turn. **Run history** charts earned Galleons per visit and same-run gains by seller, explains the fixed coach and GEPA-inspired search, and indexes every ledger entry. [Read the three-page PDF](docs/demo/nimbus-field-notes.pdf) · [Browse every run](evals/reports/README.md)

For the demo build, `python3 docs/demo/dashboard_data.py --check` reconciles the embedded results and voice transcript fingerprints with the frozen evidence. To regenerate audio, run `docs/demo/dashboard_voice.py MODEL VOICES calls.json` with Python, Kokoro-ONNX 0.5.0, its [v1.0 model and voice pack](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.0), SoundFile and FFmpeg. Use `python3 docs/demo/dashboard_data.py --voice-asset calls.json` to embed the result.

[Repo guide](docs/README.md) · [Changelog](CHANGELOG.md) · [Agent setup](docs/agent.md) · [Evaluations](evals/README.md) · [Roadmap](docs/roadmap.md)

## What I did and how I used Codex

I’m Jordi Catafal. I built Nimbus with Codex. I set the shop rules, chose what to measure, and decided which changes to keep. I used Codex to help implement changes, design evaluations, and investigate failed conversations. [Decision log](docs/decisions.md) · [Example investigation](evals/intent/investigation.md)

I checked Codex’s diagnoses against the original conversation, the shop rules, and the recorded order. For the purchase-authority failure, I used the exact order command from the saved visit as a regression test. The replay reproduced the prohibited booking in the frozen shop and verified that the development repair blocked it. [Checkout investigation](evals/repair/REPORT.md) · [Regression tests](tests/test_release_repairs.py)

I set the release criteria before looking at the confirmation results. G02 passed the commercial test, but the prohibited booking and two errors in the incumbent meant the comparison failed the full set of checks. I kept answer-first as the incumbent and saved G02 for a fresh confirmation after the checkout work. [Registered plan](evals/confirm/plan.md) · [Confirmation results](evals/confirm/REPORT.md)

## Visit the shop

The subscription route uses Python 3.10+, macOS and the Codex CLI signed in with ChatGPT with access to `gpt-6.2-sol`. The subscription adapter was tested with Codex CLI 0.172.0. Check your subscription login with `codex login status`, then run:

```sh
python3 nimbus.py
```

Try “I’m a new rider. I want a touring broom and can spend 60 Galleons.” The clerk quotes the Alder Rambler at 55. You can revise your budget, type `catalog` or type the displayed `buy alder 55` to place one simulated order. Type `quit` to leave.

For the OpenAI API instead, supply `OPENAI_API_KEY` in your environment and run `python3 nimbus.py --provider openai`. Optionally set `OPENAI_MODEL`. You choose the provider explicitly. The subscription route never falls back to API billing.

Each visit runs in memory. The model interprets ordinary language. The shop sets prices and validates requirements and consent. See the [company handbook](docs/ontology.md) for the catalogue and sales rules.

Use Python 3.12+ to run `make check` and reproduce the saved evaluation results. The [original baseline report](evals/clients/reports/001-frozen-baseline.md) records five visits per client with the [frozen seller](https://github.com/Catafal/nimbus/tree/baseline-v1).

The [catalogue-only commercial scorecard](evals/clients/ROUNDS.md) tracks earned Galleons per scheduled visit and the conversion, walkaway and booking measures for every round. [Question-first experiment](evals/clients/reports/002-question-first.md).

The current shop supports request-only lesson discounts and guild vouchers. The [discount policy](docs/ontology.md#discount-policy-v1) gives the eligible prices for every model. The [discount benchmark](evals/negotiation/README.md) compares both seller strategies on forty clients.

## License

Nimbus source code and its original documentation are available under the [MIT License](LICENSE). Third-party materials retain their own terms.
