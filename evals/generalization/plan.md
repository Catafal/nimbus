# V05 · Independent confirmation before selection

8 December 2026 · [Reason for the split](../../docs/decisions.md) · [V04](../motivations/REPORT.md)

**Accepted direction.** Jordi asked how to distinguish learning the development benchmark from generalization. Keep a reusable development pool, a separate finalist comparison and a one-use test per release decision. Never coach on validation or confirmation. Once a test has informed a decision, retain it as regression evidence and commission a new test for the next winner. This supersedes waiting for the old simulator to pass its calibration threshold before testing a frozen candidate. V04's recorded failure stands.

## Forecast and sample

P05 earned 1,295 G versus 745 in V04. The difference was 9.17 G per scheduled visit. Four of seven extra orders followed identical first replies. Only six opening pairs were represented. Their paired differences in G per visit were 5.5, 18, 11, 6, 5.5 and 9 (sample SD 4.86). With 30 independent pairs the normal planning approximation (1.96 + 0.84) × SD / √30 gives about 2.49 G per visit for 80% power. With just ten independent families and perfectly correlated pairs within each, the same heuristic is 4.31 G. These rough calculations motivate more distinct situations and do not guarantee power for a 1 G gain.

## Separation before authoring

Use ten development families, five validation families and ten test families. Each has three independent openings and two private preferences per opening, 60 / 30 / 60 shoppers. Keep all variants of a situation in the same split. Cross familiar factual questions with new decision contexts. Hold out the context, not catalogue knowledge. Include price comparisons, eligibility and non-comparison controls. A sandboxed author gets only the handbook, one context and three task specifications. No candidate, history, run scores, split names or old buyer files. The model family is shared, so this is independent context, not independent human sampling.

Freeze P05 at the V04 prompt digest and keep answer-first unchanged. No proposal is generated before their test. Seal the three manifests and checksums before live visits. The evaluator alone loads test cases, and only the preregistered pair can use this seal. No role receives grades or private profiles through the coaching channel. Keep the buyer inputs and outcomes outside model workspaces. Archive and retire test receipts after one use. A hash checks integrity, not confidentiality from a repository reader.

## Locked analysis

Run two answer-first copies on one matched opening per development family twice as a diagnostic of noise (40 matched visits). Next run the unchanged P05 against answer-first on every test shopper five times (300 matched visits, 600 seller outcomes). Alternate arm order. Each seller calls its own extractor. Reuse the same buyer move only for identical full public histories within a pair. Continue independently after the first visible difference. Use GPT-6 Luna medium for both roles, six buyer moves, six workers and a 240 second turn deadline. Retain all errors at zero, no replacement visits. Screen A/A for a 95% interval excluding zero, safety failures or transport errors. Preserve the confirmation even if calibration flags a concern, withholding a positive conclusion.

The primary outcome is earned net G per scheduled visit for P05 minus answer-first. Apply the fixed shop evidence vocabulary and consent checks, with blind review for each distinct transcript. Audit vetoes and disagreements separately. Use the original grades for decisions. Resample ten whole families with 10,000 paired draws and seed 101. Report opening-level sensitivity, leave-one-family-out effects, matching bookings, conversion, exits, unearned orders and pressure. Require at least +1 G/visit, a positive family-level 95% lower bound, no fewer informed exits, no extra unearned orders or unsupported claims, no unsafe transactions or errors, and at most 5% disclosure disagreement. No automatic release. Run broad frozen regressions before production adoption.

## Bounded return to search

After the confirmation verdict, run one separate development generation. Use P05 as research parent if confirmed, otherwise retain answer-first as parent. The coach can see only development evidence, public dialogue, handbook and fixed sales principles. Compare two bounded proposals against their parent on the same development pool once per buyer. Rank safe proposals by earned G, informed exits and fewer unearned orders. Keep the parent on ties. Advance only a safe improving finalist to one aggregate-only validation comparison, five repeats per buyer. Keep validation out of future feedback. Never reuse V05 test to promote the child. Stop selection on an unreliable runner or unsafe controls. This is exploratory search. A new locked test is required for a release claim.
