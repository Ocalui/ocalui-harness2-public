# Security Policy (`SECURITY.md`)

## Frontend Security Architecture

1. **Strict Content Security Policy (CSP) & Referrer Policy:**
   - `index.html` enforces `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; font-src 'self'; connect-src 'self'; base-uri 'self'; form-action 'none'; object-src 'none';` and `<meta name="referrer" content="no-referrer" />`.
   - **Hosting Header Recommendation:** Because browsers ignore `frame-ancestors` inside `<meta>` CSP tags, deploy with HTTP response headers `Content-Security-Policy: frame-ancestors 'none'` and `X-Frame-Options: DENY` for clickjacking protection.
2. **XSS & DOM Safety:**
   - All rendered copy uses React JSX text escaping; raw HTML injection (`innerHTML`, dynamic script evaluation) is forbidden and blocked by `scripts/check-public-hygiene.py`.
3. **Runtime Schema Validation:**
   - `src/schema.ts` validates `public/data/harness2-round.json` at load time via `HarnessRoundBundleSchema` (`zod`).
4. **Public-Record Hygiene Gate:**
   - `scripts/check-public-hygiene.py` runs locally and in `.github/workflows/ci.yml` to block committed `.env` files, API keys, private keys, hardcoded home paths, private notebook URLs, personal emails, NDA leaks, unsafe DOM/XSS sinks, and placeholder code stubs.

## Reporting a Vulnerability

If you discover a security or privacy exposure in this repository, please open a private security advisory on GitHub or contact the repository maintainer directly rather than posting exploits in public issues.
