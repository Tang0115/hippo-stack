---
name: hippostack-specialists
description: "hippostack expert jobs, run through the normal hippostack chain using hippostack's own playbooks: design (new look, options, mockup to page), docs, security checks, live-site monitoring, iPhone testing and fixing, performance (make it faster), formal proofs that something can never break, and big migrations or rewrites. Use for: make it look better, design options, write docs, is it secure, did the deploy break anything, make it faster, prove it can never break, migrate everything to X."
---

# hippostack-specialists

Follow `~/.claude/hippostack/shared/specialists.md`: it says which playbook fits the owner's words,
how the job runs, and how to report each area in plain words.

1. Pick the area from the table in specialists.md. Several apply → do them as separate jobs in
   the order that makes sense, and tell the owner the order in one line.
2. Read that one playbook (`~/.claude/hippostack/shared/playbooks/<area>.md`), nothing else from the table.
3. Run the normal `hippostack` Change playbook (translate, plan, build, test, final, improve,
   notebook, report) with the playbook's method inside plan and build.
4. Everything hippostack already guarantees still holds: numbered items traced to proof, the
   hand-back form, real-user testing for anything a user touches, report page, ask before
   shipping.
5. Log friction with the playbook (unclear steps, missing tools) to the friction log, so
   `hippostack-improve` can fix the playbook next time.
