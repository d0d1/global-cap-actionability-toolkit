# Global CAP Actionability Toolkit

Zero-cost, offline starter kit for improving the machine-actionability of Common
Alerting Protocol (CAP) examples from the perspective of downstream consumers.

This repository is a companion to
[`d0d1/global-cap-audit`](https://github.com/d0d1/global-cap-audit). It turns the
paper's practical recommendations into safe starter artifacts: synthetic CAP XML
examples, a local file checker, self-audit checklists, GitHub Actions templates,
and aggregate-first responsible-reporting templates.

## Safety posture

- **Offline by default.** The checker accepts local XML files only. It does not
  fetch live feeds or call public emergency infrastructure.
- **Synthetic examples only.** Example alerts use `status=Exercise` and include
  "not a real alert" notes.
- **No naming-and-shaming.** The toolkit does not include real feed URLs,
  source registries, authority rankings, or public per-agency reports.
- **Not operational advice.** Results are development checks for improving
  machine readability; they are not emergency-management recommendations.
- **Not a replacement.** This complements, but does not replace, CAP profile
  validation, WMO CAP Checker, Alert-Hub, or the `global-cap-audit` research
  pipeline.

## Zero-cost operating model

Everything in v0.1 runs with local Python and public GitHub repository features:

- no paid APIs;
- no paid hosting;
- no cloud database;
- no scheduled live monitoring;
- no required GitHub Pages deployment;
- no curated real-feed registry.

## Quick start

```bash
python -m pip install -e '.[dev]'
cap-toolkit check examples/conformant.xml
pytest -q
```

The checker exits nonzero if any checked file fails an actionability component.
Use deficient examples to see the kinds of findings it reports:

```bash
cap-toolkit check examples/missing-language.xml --format json
```

## Repository contents

| Path | Purpose |
| --- | --- |
| `examples/` | Synthetic CAP XML examples for conformant and deficient cases |
| `src/cap_actionability_toolkit/` | Local file checker and CLI |
| `checklists/publisher-self-audit.md` | Manual self-audit checklist for CAP publishers |
| `templates/responsible-report.md` | Aggregate-first report template |
| `templates/private-issue-template.md` | Private issue template for serious persistent problems |
| `templates/github-actions-cap-self-test.yml` | Copyable CI template for local sample files |

## Component checks

The v0.1 checker covers a small, transparent subset of the companion paper's
machine-actionability dimensions:

- CAP XML parseability;
- required CAP fields;
- explicit language metadata;
- temporal coherence;
- machine-actionable area information through polygon, circle, or geocode.

It intentionally does **not** implement live reachability, feed discovery,
source-universe auditing, scoring against real public feeds, or dashboards. Those
belong in the canonical research pipeline after responsible-review gates.

## Responsible use

Use this toolkit to improve your own examples and publication practices. Do not
publish negative findings about third-party alerting authorities from local
checker output without a separate responsible-disclosure process.

## License

MIT.
