# GTFS Audit

Validate a General Transit Feed Specification (GTFS) Schedule ZIP locally before publishing it. The tool checks core tables, identifiers, references, stop order and service-day times. It never uploads or modifies the archive.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB) ![Dependencies](https://img.shields.io/badge/dependencies-standard%20library-16A34A) ![License](https://img.shields.io/badge/license-MIT-8B5CF6)

<img src="assets/preview.svg" alt="Animated transit route validation illustration" width="100%">

## Checks

- Required core files and required columns.
- Duplicate route, trip and stop IDs.
- Trip-to-route and stop-time-to-trip/stop references.
- Non-negative, increasing stop sequences per trip.
- Arrival/departure time syntax; service-day hours above 24 are accepted.

This is a focused core-table validator, not a complete certification of every optional GTFS extension.

## Run

Python 3.10+; no third-party packages.

```bash
python3 main.py ./feed.zip
python3 main.py ./feed.zip --json
python3 -m unittest discover -s tests -v
```

Exit code: `0` means no errors; `1` means the feed contains errors.

## Example

```text
ERROR trips.txt:12: Unknown route_id: ROUTE-X
ERROR stop_times.txt:87: stop_sequence is not increasing for trip T-42
```

## Format reference

The checks follow the core Schedule file and field conventions in the [GTFS Schedule Reference](https://gtfs.org/documentation/schedule/reference/). The implementation is read-only and works offline.

## Contributing

Add a small fixture for each new validation rule and run the test suite before opening a pull request.

## License

MIT. See [LICENSE](LICENSE).
