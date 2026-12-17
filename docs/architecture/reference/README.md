# Design reference

Research, alternatives and lessons gathered during the 2026-12 redesign, kept so a later design question can start
from what was already weighed. Everything here is **historical**: dated findings, proposals and their state at the
time. None of it is an instruction, and none of it describes how Laima works now. Current rules live in their owner
files, mapped in [the architecture index](../README.md); where this reference and an owner disagree, the owner wins.

No session loads these files. Read one when a design question touches its subject, then check the claim against the
current core and fresh evidence before relying on it.

| File | Holds | Use when |
|-|-|-|
| [step-notes.md](step-notes.md) | The sixteen step and decision notes behind the early task flows: purpose, routes, evidence and effort guidance | Revisiting what an action or a branch point should own |
| [orchestration-research.md](orchestration-research.md) | Three early topologies and a hybrid, nine orchestration patterns from other tools with sources, three core designs, the recommendation and a deciding test | Changing how sessions are organised, woken or supervised |
| [model-tiers-research.md](model-tiers-research.md) | Tier and effort per role, escalation by failure type, evidence on effort and cross-family review, a tier-based config shape | Choosing or tuning routes for roles |
| [proposals.md](proposals.md) | Ideas borrowed or rejected from other agent toolkits, the proposals filed as issues #13 to #27 with their done tests and dependencies, and lessons from reviewing PR #12 | Picking up one of those proposals or judging a similar one |

Figures and model names are as reported on the date given in each file. Vendor-run numbers are directional, not
controlled proof for Laima, and none of the designs here were tested on Laima when written.
