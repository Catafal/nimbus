# How a visit works

The terminal in nimbus.py sends explicit commands to the shop and free text to the selected provider. The provider extracts the rider's stated requirements and decline intent. The shop owns its catalogue, checks fit, displays the offer, and accepts an exact confirmation for that offer. A visit holds at most one simulated order in memory.

Dependencies run from nimbus to broom and providers. The two modules are independent. This keeps money, eligibility and acceptance reproducible while the provider interprets ordinary language.
