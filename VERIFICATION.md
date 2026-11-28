# Verification record

Checked on macOS, 28 November 2026, with the locked environment and fictional records.

## Passed

- 17 deterministic verification tests: ownership, approval, decline, expiry, stale quotes, seat availability, cancellation/refund, duplicate confirmation, masking, retrieval, checkpoint syntax, backup preservation and finish behaviour.
- 15 dedicated booking regression checks at checkpoint 21.
- All 23 checkpoint snapshots compile and agree with the numeric manifest.
- Live raw loop: booking lookup and grounded answer.
- Live LangChain with MCP: booking lookup and Sunday flight search.
- Live managed Agents API: booking lookup and a same-session follow-up; temporary remote sessions deleted afterwards.
- Live HTTP flow: quote S$70, no write before approval, confirmation saved once, duplicate approval returned the same result; simulated tool failure produced an alert, then recovery succeeded.
- Browser: live booking/seat answer, tool arguments/results, itinerary card, configuration save and trace refresh.
- Local app restart survives completion of the launcher command on macOS.

## Limits and classroom rehearsal

- Windows bootstrap and process management are implemented but have not been exercised on a Windows laptop.
- A fresh learner laptop, restricted corporate device and large class have not been rehearsed.
- Codespaces provisioning, a hosted click-only builder, class-workspace publishing and second-account access checks remain pending. The supplied configuration panel is local and changes instructions only.
- Optional LangSmith export has not been verified with classroom credentials.
- Live model output varies. The five-case live evaluator checks tool presence, not complete answer quality. Review the answers as well.
- Price fields remain unconfigured until actual current model rates are supplied. PII masking is deliberately limited; this is not production authentication or a production airline system.

No instructor API key is included. Verification does not establish production readiness.
