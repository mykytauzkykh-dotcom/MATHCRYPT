# Reference verification — Phase 3 (28 Nov 2026)

Every one of the 22 references in manuscript v0.3 was checked for authors, title, venue, year, pages and identifier
against an authoritative or bibliographic source reachable from this environment (publisher or DOI page, AMS, dblp,
NIST, IETF/RFC Editor, author pages, OEIS). **Unverified details are marked ⚠ and are flagged in the manuscript or
left out of it.**

| # | Reference (as in v0.3) | Checked against | Result |
|---|---|---|---|
| 1 | Uzkykh, *MATHCRYPT 6.0…*, v6.0.0, Zenodo, 2026, doi:10.5281/zenodo.24540765 | Repository `CITATION.cff`, which was copied from the published DataCite record in Phase 1 | ⚠ **Not re-fetched in Phase 3.** The doi.org request failed from this environment and the record is not indexed by web search. Please confirm on zenodo.org before submission |
| 2 | Miller 1976, J. Comput. Syst. Sci. 13(3) 300–317, doi:10.1016/S0022-0000(76)80043-8 | Phase 2: author page, dblp | verified |
| 3 | Rabin 1980, J. Number Theory 12(1) 128–138, doi:10.1016/0022-314X(80)90084-0 | Phase 2; reconfirmed in Phase 3 in the AMS reference list of Arnault 1995 | verified |
| 4 | Jaeschke 1993, Math. Comp. 61(204) 915–926, MR 94d:11004 | Article PDF (front page: "volume 61, number 204, October 1993, pages 915–926"); D. J. Bernstein's bibliography (MR number) | verified. ⚠ **DOI 10.1090/S0025-5718-1993-1192971-8 not confirmed** by any reachable page, so **removed** from v0.3; MR number given instead |
| 5 | Sorenson & Webster 2017, *Strong pseudoprimes to twelve prime bases*, Math. Comp. 86(304) 985–1003, doi:10.1090/mcom/3134 | AMS article page (Phase 2 and Phase 3); arXiv 1509.00864 | verified |
| 6 | Baillie & Wagstaff 1980, Math. Comp. 35(152) 1391–1417, doi:10.1090/S0025-5718-1980-0583518-6 | Phase 2 AMS page; DOI also cited by MathWorld | verified |
| 7 | Jia & Harman 2011, IEEE TSE 37(5) 649–678, doi:10.1109/TSE.2010.62 | Article PDF header (vol. 37, no. 5, Sept/Oct 2011, p. 649); researchr; IEEE record | verified |
| 8 | Just, Jalali, Inozemtseva, Ernst, Holmes, Fraser 2014, FSE '14, 654–665, doi:10.1145/2635868.2635929 | Author pages (UW, UMass); paper PDF | verified |
| 9 | Chen, Kuo, Liu, Poon, Towey, Tse, Zhou 2018, ACM Comput. Surv. 51(1), Art. 4 (pp. 4:1–4:27), doi:10.1145/3143561 | Author page (HKU); Nottingham repository | verified |
| 10 | Claessen & Hughes 2000, ICFP '00, 268–279, doi:10.1145/351240.351266 | Phase 2 | verified |
| 11 | W. M. McKeeman, *Differential testing for software*, Digital Technical Journal 10(1) (1998) 100–107 | dblp (journals/dtj/McKeeman98, "Volume 10, Number 1, 1998"); BibSonomy (December 1998) | **verified (resolved in Phase 3)**. The journal has no DOI. The first name "William" was added |
| 12 | Knuth, TAOCP Vol. 2: *Seminumerical Algorithms*, 3rd ed., Addison-Wesley, 1997, ISBN 0-201-89684-2 | Publisher (InformIT/Pearson), WorldCat, Knuth's page | verified; ISBN added |
| 13 | Crandall & Pomerance 2005, 2nd ed., Springer, doi:10.1007/0-387-28979-8 | Phase 2 | verified (note: the 2001 first edition has a different DOI) |
| 14 | Webster & Tavares, *On the design of S-boxes*, CRYPTO '85, LNCS 218, Springer, 1986, 523–534, doi:10.1007/3-540-39799-X_41 | Springer PDF (header "LNCS 218, pp. 523–534, 1986"); researchr | verified. The conference was in 1985 and the proceedings appeared in 1986; v0.3 cites 1986 |
| 15 | Maurer 1995, J. Cryptology 8(3) 123–155, doi:10.1007/BF00202269 | Phase 2 | verified |
| 16 | Madeyski, Orzeszyna, Torkar, Józala 2014, IEEE TSE 40(1) 23–42, doi:10.1109/TSE.2013.44 | Phase 2 | verified |
| 17 | de Moura & Ullrich 2021, CADE-28, LNCS 12699, 625–635, doi:10.1007/978-3-030-79876-5_37 | Phase 2 | verified |
| 18 | The mathlib Community 2020, CPP '20, 367–381, doi:10.1145/3372885.3373824 | Phase 2 | verified |
| 19 | Chen, Moody, Regenscheid, Robinson, Randall, NIST SP 800-186, Feb 2023, doi:10.6028/NIST.SP.800-186 | NIST CSRC page (authors, date, DOI) | verified. The author order on CSRC is Chen, Moody, Regenscheid, Robinson, Randall; v0.3 follows it (v0.2 had a different order) |
| 20 | Langley, Hamburg, Turner, RFC 7748, 2016, doi:10.17487/RFC7748 | Phase 2 | verified |
| 21 | Certicom Research, *SEC 2: Recommended Elliptic Curve Domain Parameters*, Version 2.0, 27 Jan 2010 | secg.org/sec2-v2.pdf (title page) | **verified (resolved in Phase 3)**. The author is "Certicom Research" (contact D. R. L. Brown); no DOI |
| 22 | OEIS A014233 and A217255 | oeis.org pages fetched | verified. A014233 terms 12 and 13 equal ψ₁₂ and ψ₁₃ as used here, and the first 12 terms of A217255 equal the strong Lucas pseudoprimes found by our oracle |

## Removed or changed in v0.3
* [4]: the unconfirmed DOI was removed and the MR number added.
* [11]: details completed.
* [12]: ISBN added.
* [14]: year set to 1986 (publication year).
* [19]: author order corrected.
* [21]: author and date completed.

**Remaining ⚠:** [1], which the author can confirm on Zenodo.
