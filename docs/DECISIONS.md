# Decisions

Newest first. Never delete an entry. To change a decision, add a new entry that
supersedes the old one and explains why.

---

### D-002 · 2026-10-28 · Don't treat "failure memory" as the contribution
- **Decision:** Reframe the starting idea from *storing failure lessons* towards
  *deciding when a stored lesson should influence action* (trust / adapt / reject) and
  *measuring harmful reuse*. This is provisional until the next reading pass.
- **Why:** ExpeL and ReasoningBank already store and reuse lessons from failures. Recent
  2026 work (2604.27003, 2610.27406) points to negative transfer and error reproduction
  as the open problem.
- **Alternatives considered:** Keep the original framing and win on engineering (rejected:
  that would be an engineering project, not research). Drop memory entirely (premature).
- **Revisit if:** A full read of 2610.27406 or a targeted search shows that applicability
  gating is already well studied.

### D-001 · 2026-10-28 · Project setup
- **Decision:** Repository `agent-experience-lab` in `~/Documents/Projects_Dev`.
  Research docs live in `docs/`. Original material is in `docs/references/`. No code
  and no tech stack yet.
- **Why:** The name is neutral, so it survives a change of topic ("failure-aware" may not
  be the final framing). The brief says architecture comes before code.
- **Revisit if:** The topic settles and a more specific name fits.
