# Publication readiness — final verdicts (Phase 4, 30 Nov 2026)

The Phase 3 publication criteria are **not redefined**. B1 and B2 remain UNRESOLVED and B3 PARTIALLY RESOLVED.
Where a verdict below is "READY WITH DOCUMENTED LIMITATIONS", it is so **only if the author consciously accepts those
open blockers as stated limitations**. Nothing may claim external or formal verification or Firefox/Safari support.

## 1. GitHub software release — **READY WITH DOCUMENTED LIMITATIONS**
**For:**
* The fixes (including S1) passed the full regression: pytest 32/32; 2 126 334 differential cases, 0 failures;
  33 867 field checks; 257/257 in two Chromium engines, online and offline; UI smoke 44/44 tabs.
* The publication-safe history is verified: 0 name matches over all objects, no secrets, fsck clean.
* The release notes state every untested item.

**Against:**
* Firefox and Safari behaviour is unknown. For a browser application this is the most serious practical gap; running
  the 30-minute B3 check first is strongly recommended.
* The version label is still `7.0.0-rc.1`. Either publish it as a GitHub *pre-release* or change it to 7.0.0
  (`GITHUB_RELEASE_INSTRUCTIONS.md` step 2).

## 2. Zenodo software and research archive — **NOT READY** as a final 7.0.0 deposit
**For:**
* The metadata are complete and checked against the 6.0.0 record.
* The release-candidate archive has been built and checksummed.

**Against:**
* A Zenodo version is permanent, and the archive presents *verification* materials whose two central external
  checks (B1, B2) have not run.
* Per the Phase 4 rule, the archive is labelled a release candidate.

**Becomes READY WITH DOCUMENTED LIMITATIONS if** the author either runs B1–B3, or explicitly chooses description
option (a) in `ZENODO_DESCRIPTION.md`, which states that these checks were not executed.

## 3. Scientific preprint — **READY WITH DOCUMENTED LIMITATIONS**
**For:**
* v0.4 reports only executed experiments.
* It separates known results, empirical findings and unconfirmed novelty.
* It reports external and formal checks as not done.
* It gives cluster-bootstrap intervals and states that the middle of the ranking is unresolved.
* All 22 references are verified.

**Condition:** publish the code first (GitHub), so that the availability statement can point to a public
repository.

**Remaining scientific limitations:**
* a single project;
* a single rater for equivalent mutants;
* author-dependent oracles;
* a procedural, locally hash-committed blinding.

## 4. Peer-reviewed journal (SoftwareX) — **NOT READY**
**Against:**
* The manuscript is ≈ 5 600 words and is not in the mandatory OSP template; the SoftwareX OSP limit is 3000 words
  and the template is mandatory.
* The genre does not match: SoftwareX publishes descriptions of software, while v0.4 is a verification case study.
* The software is not yet public.
* B1 and B2 are unresolved.
* The official Guide for Authors could not be retrieved, so every **[verify]** item is open.

See `journal/SOFTWAREX_SUBMISSION_CHECKLIST.md`.

## Is the final archive safe to publish?
**Yes, with respect to privacy and secrets.**
* `MATHCRYPT_public-v7.0.0_FINAL.bundle` and the release archives contain no `private/` material and no occurrence
  of the external expert's name.
* They contain no credentials, keys or tokens, and no assistant workspace paths.

**Two author decisions remain before publishing:**
* **Commit identities** of the post-6.0.0 commits show the author's personal e-mail address. The same address is
  already public in the 6.0.0 commits on GitHub, so nothing new is disclosed. The author may still prefer the
  GitHub no-reply address; rewriting it is a one-line change to the history script.
* **Supervisor contributor:** whether to list the supervisor in the 7.0.0 metadata.

**The private bundle `MATHCRYPT_research-v7.0-phase4.bundle` is NOT safe to publish.**
