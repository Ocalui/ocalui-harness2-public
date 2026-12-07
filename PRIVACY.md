# Privacy by Design (`PRIVACY.md`)

`ocalui-harness2-public` is engineered according to GDPR Article 25 (**Data Protection by Design and by Default**).

## Data Minimization & Zero Collection Guarantee

- **Zero runtime PII collection:** The client application accepts no user sign-ins, forms, or personal identifiers (`form-action 'none'`).
- **Zero cookies & zero tracking:** No cookies, `localStorage` trackers, fingerprinting, or analytics SDKs are loaded.
- **Zero third-party runtime calls:** All UI artifacts compile statically into `public/data/harness2-round.json`; `connect-src 'self'` blocks outbound telemetry and third-party API calls.
- **Zero backend storage:** No database or user session store exists in production.
- **Public-record boundary:** Private raw reflection notes (`.ustht/raw/`), runtime `.env` files, personal emails, private notebook URLs, and restricted NDA employer references are excluded by `.gitignore` and enforced by `scripts/check-public-hygiene.py`.

## Contact & Erasure

Because no visitor data is collected, stored, or processed at runtime, there is zero stored personal visitor data to access, rectify, or erase.
