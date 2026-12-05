# Nimbus architecture

| Module | Owns | May import |
| --- | --- | --- |
| [nimbus.py](../nimbus.py) | Terminal entry point, turn loop and provider selection | `broom` and `providers` |
| [broom.py](../broom.py) | Catalogue, rider brief, reply wording, quotes and simulated orders | Standard library |
| [providers.py](../providers.py) | Extraction prompt and schema, model transport and output validation | Standard library |

The terminal sends explicit commands to the shop and free text to the selected provider. It passes the extracted facts to the shop, which decides what to say and applies the same price, fit and consent rules on each route. A visit holds at most one order in memory.

The offline [dependency test](../tests/test_architecture.py) checks that the shop and provider remain independent and never import the terminal. The [agent setup](agent.md) documents the prompts, tools and model settings.
