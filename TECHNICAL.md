# Design decisions and verification

The input is one unmodified Git revision of the organizer-approved Click repository.
One deterministic Python command turns it into five semantically different tasks:
sequence validation, numeric-grid validation, JSON serialization and stream routing,
command-resolution precedence, and inherited option-source lookup.

The generator derives requirements and parameters from a seeded rule family.
Reference code and independent assertions are separate templates. The pinned source
snapshot is recreated in a fresh working directory for every local trial. The
verifier loads its regression tests from a fresh upstream archive, not from the
candidate's editable copy. Test manifests are generated from pytest collection.
The reference patch is never placed in the candidate environment. The Dockerfile
restores the full Git commit rather than manufacturing a new baseline commit.

No-op, reference and mutant are validated independently. Per-test JUnit reports
are kept as evidence. A regression failure forces zero; otherwise the share of
passing feature tests determines the score. Tool/collection failures leave the
reward unset. The upstream pytest profile deselects the project's stress cases;
the results do not claim those cases ran.

The five mutants respectively accept duplicates, ignore the step grid, escape
Unicode, let an alias shadow a real command, or skip a nearer DEFAULT provenance.
Each was rejected for a feature assertion while upstream tests remained green.
Seed 17 is a repeatability check, not a claim of five additional feature families.

The delivered files were created and assessed locally on Click 8.5.1. Harbor
0.25.0 parsed all task configs and required package paths. Docker execution and
live model trials were not run. The current authoring path is deterministic.
Optional Claude Crew dispatch can be used for candidate implementations; it is
not part of the included scoring evidence.
