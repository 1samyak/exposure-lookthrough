# exposure-lookthrough

Expand long-only nested fund holdings, with explicit unknown exposure and cycle detection.

This zero-dependency Python tool is designed for analysts, data engineers, and developers working with explicit, local finance data. It makes no network calls, does not place orders, and is not investment, legal or tax advice.

## Quick start

Python 3.10+; no package installation required.

```sh
git clone https://github.com/1samyak/exposure-lookthrough.git
cd exposure-lookthrough
python lookthrough.py example.json
python -m unittest -v
```

Use `-` to read JSON from stdin. Successful output is JSON; malformed or unsupported input returns exit status 2 and a diagnostic to stderr. Decimal results are represented as strings to avoid float rounding.

## Input and output

```json
{
  "portfolio": {
    "F1": ".6",
    "F2": ".4"
  },
  "funds": {
    "F1": {
      "F2": ".5",
      "ABC": ".5"
    },
    "F2": {
      "ABC": ".25",
      "XYZ": ".50",
      "undisclosed": ".25"
    }
  },
  "known_leaves": [
    "ABC",
    "XYZ"
  ]
}
```

The included [example output](example-output.json) is generated from this synthetic fixture.

The portfolio and every known fund map asset/fund IDs to fractional weights summing exactly to one. Explicitly list known direct leaf assets (including cash, if appropriate). Expand paths by multiplying weights along each edge, aggregating the same leaf across different paths. A missing fund/leaf identifier remains unresolved, never assumed to be a direct asset. Missing portions within a fund must be explicitly labeled unknown. Zero-weight edges are ignored; nonzero cycles are rejected, and depth 100 and 10,000 leaf paths are bounded to protect local runtimes. Assumes long-only fully allocated holdings, same as-of date and no derivatives/leverage. Do not use stale fund holdings or treat partial coverage as complete exposure.

## License

MIT. See [LICENSE](LICENSE).
