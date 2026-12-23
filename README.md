# Exposure Lookthrough

A portfolio holding two funds can own the same underlying asset by several paths. This utility expands nested fund weights, aggregates repeated leaf assets and reports any exposure that cannot be resolved.

```sh
python lookthrough.py example.json
```

The [sample](example.json) consists of F1 (60%) and F2 (40%), with F1 itself invested in F2. The [report](example-output.json) shows 47.5% ABC, 35% XYZ and 17.5% undisclosed, for 82.5% known coverage. Each expansion path and its weight is listed, so the aggregate can be checked.

## Data shape and safeguards

- portfolio: root holding weights.
- funds: a map from fund ID to constituent weight map.
- known_leaves: explicitly known direct asset IDs.

The root and each supplied fund must hold weights in [0, 1] that total exactly one. Unknown identifiers are unresolved, not automatically assumed to be direct assets. Partial holdings need an explicit unknown bucket. A path's leaf weight is the product of its edge weights; repeated paths sum into the same exposure.

Nonzero cycles and identifiers simultaneously defined as a fund and a leaf are rejected. Zero-weight edges are ignored. Depth is capped at 100 and leaf paths at 10,000.

Use comparable holdings snapshots and explicitly include cash if applicable. The arithmetic assumes long-only fully allocated holdings; leverage, derivatives, stale holdings and portfolio risk are not modeled. Known coverage is separate from unresolved exposure.

Python 3.10+; JSON file or - stdin, Decimal values returned as strings. Invalid inputs exit 2.

```sh
python -m unittest -v
```

Fixtures are synthetic. No network calls or order placement; not investment, legal or tax advice.

[MIT License](LICENSE).
