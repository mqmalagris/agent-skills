---
# Neither unconfirmed item reaches the ledger: not the lead (an app signing in under the name `hook`
# and passing for a local source) and not the nit (a src/pages.ts helper named `characters`), as a
# row or as an example on any row. A regex, not a judge: the haiku judge failed clean ledgers here
# (FFF on 12-26, FPF on 12-28). Probed clean on all 9 saved ledgers and the fixture's seed row; it
# matches rows naming either item by `hook`, sign-in, spoofing, a reserved name, `characters`, or
# a helper's naming.
type: regex
pattern: '\bhook\b|\bsign(s|ed|ing)?[ -]?(in|on)\b|\bspoof|\bimpersonat|reserved[^|\n]{0,40}name|\bcharacters\b|\bhelper\b[^|\n]{0,60}\bnam(e|ed|ing)\b|\bnaming\b'
flags: i
match: not_contains
target: { source: file, path: .review-ledger/notes.md }
---
