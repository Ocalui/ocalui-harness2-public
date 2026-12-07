# Guardrails: Modern-Web-Guidance & `/ocaluiux` Harness v2.0

## Performance & Core Web Vitals (`[NB-01]`)
- CLS floor: `0.00`, INP `< 50ms`, LCP `0ms` render delay.
- Bundle budgets: `Index <= 28 kB` gzip, `First render <= 330 kB`.
- Prefer CSS `@container` (`container-type: inline-size`) over viewport-fragile JS measurement.

## Viewport Tiers & Accessibility (`[NB-02]`)
- Support cramped viewports down to `844x390` (`short`, `tight`, `cramped`).
- Non-negotiable `44px` WCAG 2.5.5 touch-target floor (`min-h-11` / `.touch-floor`).

## Token Hygiene & Motion (`[NB-03]`, `[NB-09]`)
- Typography uses named `prose-*` roles (`typeLayerBan`); never raw ad-hoc text sizes.
- Transitions consume CSS variables (`var(--dur-*) * var(--motion-scale, 1)` and `var(--ease-*)`), never literal `150ms` in inline styles.
- Border radius strictly `rounded-sm` (`2px`), 1px hairline borders, zero decorative drop-shadows.
- Tenet canvas probes: Creative `BLOOM · CELESTIAL (3.2x)`, Quality `SCAN · SPECIMEN (6.0x)`, Operational `COMPILE · RAILS (5.0x)`.

## Inter-Agent Protocol (`[NB-07]`)
- 4-stage loop: `Sensor -> Arbitrator -> Executor -> Memory`.
- Typed YAML packets: `EVIDENCE_PACKET`, `DISPATCH_ENVELOPE`, `RECEIPT_PACKET`.
- Magi Red Lines: `OcaluiCrea` (visual/motion/tokens), `OcaluQA` (copy/NDA/EN+ES parity/zero em-dashes), `OcaluiOps` (DOM contracts/44px touch floor/manifest order).
