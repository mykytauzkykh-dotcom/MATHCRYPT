# Security policy

**Scope.** MATHCRYPT is an educational platform. Its cryptography (textbook RSA without padding, toy LWE, Lamport signatures, simplified ML-KEM building blocks, classical ciphers) is **not** suitable for protecting confidential data.

**Threat model of the web app.** It is a static, client-only page. User data stay in the browser (localStorage / IndexedDB). Imported files (JSON, ZIP, CSV-like) are parsed as data only, never executed.

**Implemented protections (see `docs/TEST_REPORT.md` for what was actually verified):** HTML escaping of user text in dynamic views; no `eval` of user input; schema, range and checksum validation of imported reproducibility packages; rejection of `__proto__`/`constructor`/`prototype` keys; size limits (30 MB) and safe ZIP parsing (stored entries only, CRC check, no path traversal); sanitising of stored dashboard counters; Web Worker with stop button for long experiments; Service Worker restricted to same-origin GET.

**Known limitations:** see `docs/KNOWN_LIMITATIONS.md`. No formal third-party security audit has been performed.

**Supported versions.** Only the latest release (6.0.0) receives fixes. Version 7.0.0 is in preparation on branch `research/v7.0`; it corrects a false primality guarantee in 6.0.0 (12 Miller–Rabin bases with the 13-base bound) — see `docs/research/MATHEMATICAL_ISSUES.md`. This was a correctness defect in an educational tool, not a vulnerability in a security product.

**External resources.** three.js is loaded from jsDelivr without Subresource Integrity; it is decorative and optional. Adding an `integrity` attribute or vendoring the file is recommended before any deployment beyond education.

**Reporting.** Please use GitHub's private vulnerability reporting: *Security* tab of this repository →
*Report a vulnerability*. Include a description and reproduction steps, and do not publish details before a
fix is available. Reports about the strength of the *educational* cryptography (for example, that textbook
RSA is insecure) are expected behaviour and documented in `docs/KNOWN_LIMITATIONS.md`.
