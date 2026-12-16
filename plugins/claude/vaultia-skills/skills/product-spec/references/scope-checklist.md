# Scope Checklist (before v1.0)

When the essentials are ✅ and the remaining sections are complete, the user picks what ships in this release. It is the last step before v1.0, because cutting scope later means reopening v1.0.

1. **Write the checklist** in the *Features and MVP scope* section: one line per functional requirement, grouped by feature (one line per feature when there are more than about 30). Tick the recommended set. An unticked line says why and where it goes (Should, later phase). A line that needs another item names it.

   ```markdown
   ### F03 — Invoices
   - [x] F03/FR-1 Create an invoice for one customer
   - [x] F03/FR-2 Create invoices in bulk for a billing period — needs F01/FR-3
   - [ ] F03/FR-4 Export an invoice as PDF — later: viewing it online covers the MVP
   ```

2. **Ask** through the choice tool: *Accept the recommended set (<n> of <m>) (recommended)* / *Choose per feature* / *I'll edit the checklist in the file*.
   - *Choose per feature*: one multi-select question per feature with its requirements as options, recommended ones first (see *Multi-select* in `asking-decisions.md`). Split a feature that has more items than the tool allows.
   - *Edit in the file*: wait until the user says it is done, then re-read the checklist.
3. **Check the dependencies** of the selection:

   | Check | When it fails |
   |---|---|
   | A ticked item needs an unticked one | Bulk invoices are ticked, but the customer billing details they read are not |
   | The primary journey can be completed | A step of the journey has no ticked requirement |
   | Rules, metrics, and criteria still have a purpose | A `BR`, metric, or AC serves only unticked items: it moves with them |
   | Every actor still has something to do | An actor has no ticked capability: update the permissions, or confirm the actor leaves this release |
   | The selection matches the decisions | A ticked item contradicts a ✅ decision, or an unticked one was decided as Must |

   For each conflict, propose a fix (keep the needed item, or a smaller alternative) and ask it through the choice tool, up to 3 independent conflicts per call, until none is left.
4. **Apply.** Unticked items move to a later release in the feature table with their reason: never deleted, IDs kept. Each change from the recommended set is a decision (`D-xxx`). Bump the version and update the scope table and diagrams.
5. Ask: *Finalize v1.0 (recommended)* / *Review section by section first*.
