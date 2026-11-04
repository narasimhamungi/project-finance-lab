# Claims ledger

Generated 2026-11-04 from the repo's own README Status and findings table.

| Claim | Tag | Evidence |
|---|---|---|
| Senior debt sized on sponsor case, sculpted to target DSCR, frozen before stresses; built in Python and Excel, reconciled across 34 input sets | Demonstrated | README Status, `excel/regression/` |
| 44 pytest tests including Hypothesis property tests of the identities | Demonstrated | CI badge |
| Workbook regression: 34 cases x 15 outputs, 510/510 checks pass at 1e-6 in LibreOffice; caught and fixed an equity-IRR bug for negative-IRR cases | Demonstrated | `excel/regression/` |
| VBA harness (circularity loop, stress grid, bisection, regression in Excel) | Unsupported — explicitly marked not built, spec only | README Status (unchecked box), `docs/vba_spec.md` |
| Stress cases represent a rating agency's base/rating case or criteria | Unsupported, and README already disclaims this explicitly | README header |
| Example findings (DSCR, LLCR, IRR figures) reflect a real project | Unsupported, and README already states inputs are hypothetical | README header |

## Action
No overclaim found. The one unbuilt item (VBA harness) is already marked unchecked in the README's own status list — consistent with how it should read.
