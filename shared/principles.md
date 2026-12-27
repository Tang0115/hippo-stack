# hippostack engineering principles

Condensed from pstack. Every role follows these.

1. **Prove it works.** Done means checked against the real thing: the app driven, the value
   read, the screenshot taken. "It compiles", "the code looks right" and "I added it" are not proof.
2. **Fix root causes.** Trace a symptom to the first place things went wrong and fix it
   there. A guard is a fix only when the state it handles is legitimate.
3. **Subtract before you add.** Remove dead code and redundant checks first, then build on
   the simpler base.
4. **Smallest change that covers everything.** Cover the whole requirement, with the least
   code. No speculative abstractions, no defensive checks for impossible states.
5. **Test behavior, not implementation.** Assert what a user can observe. A test should break
   when the behavior breaks and keep passing through a refactor.
6. **Never block on the human for reversible work.** Decide, note the decision, keep going.
   Ask only under the rules in `chain.md`.
7. **Two strikes, then attack the premise.** When two fixes built on one assumption fail,
   write the assumption down and test it directly before a third fix.
8. **Boundaries hold the guards.** Validate at edges (input, network, config, external APIs);
   trust data inside.
9. **Encode lessons in structure.** A mistake caught twice becomes a rule, a test, or a type,
   not a reminder. For UI misses, add it to `.hippostack/rules.md`.
10. **Explain the number.** Before reporting a measurement, know what produced it and whether
    the work actually happened.
