# Publisher self-audit checklist

Use this checklist before publishing or changing CAP examples, feeds, or
documentation. It is a development aid, not operational emergency advice.

## Discoverability and reachability

- [ ] The public feed URL is documented in a stable place.
- [ ] The feed can be fetched without authentication.
- [ ] Empty feeds are clearly empty rather than malformed or ambiguous.
- [ ] Example files can be checked locally without contacting production systems.

## CAP XML parseability

- [ ] CAP XML examples parse as XML.
- [ ] The root element is `alert` in the CAP 1.2 namespace.
- [ ] Required top-level fields are present: `identifier`, `sender`, `sent`,
      `status`, `msgType`, and `scope`.
- [ ] Each `info` block includes `category`, `event`, `urgency`, `severity`, and
      `certainty`.

## Downstream actionability

- [ ] `info/language` is explicit when language-specific routing or display is
      expected.
- [ ] Temporal fields are parseable and coherent; `expires` is after `effective`
      and `onset` when those fields are present.
- [ ] Affected areas include machine-actionable geometry or geocodes, not only
      prose descriptions.
- [ ] Identifiers are stable enough for downstream deduplication.

## Responsible reporting

- [ ] Public reports are aggregate-first.
- [ ] Public reports avoid authority-specific negative naming unless a separate
      responsible-disclosure process is complete.
- [ ] Reports do not include live alert text, personal contact fields, or direct
      feed URLs unless there is an explicit release decision.
