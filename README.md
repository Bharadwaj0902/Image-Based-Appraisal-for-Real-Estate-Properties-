# Image-Based Appraisal for Real Estate Properties

[![Tests](https://github.com/Bharadwaj0902/Image-Based-Appraisal-for-Real-Estate-Properties-/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Bharadwaj0902/Image-Based-Appraisal-for-Real-Estate-Properties-/actions/workflows/tests.yml)

This repository preserves the property management portion of a Django project. The excerpts show how buyers request properties, sellers manage listings and agents handle requests. The runnable Python module calculates a map center from nearby landmarks.

**Project scope**  
The original Django settings, models, forms, templates, image dataset and valuation model are absent. The tests cover selected view logic and coordinate processing. They do not measure appraisal accuracy or run a complete Django site.

## Demo preview

![Illustrated appraisal project: buyer, seller, and agent workflows and a synthetic map-center example](./preview.svg)

This illustration shows the archived property workflows and standalone map helper, not a live appraisal or model result.

## Explore the code

| File | Responsibility |
| --- | --- |
| [Agent views](527.py.txt) | View requests, assign an agent, mark requests sold and select chat contacts |
| [Buyer views](527%282%29%2Cpy.txt) | View listings and the signed-in buyer's requests |
| [Seller views](527%283%29.py.txt) | Manage listings, location markers and geocoding |
| [Location utilities](locations.py) | Validate coordinates, extract a geocoding result and average nearby markers |

The three text files are archival excerpts with missing indentation and incomplete statements. Use the example below to run the location code independently.

## Calculate a map center

Run this in a Python shell from the repository root.

```python
from types import SimpleNamespace
from locations import map_context

landmarks = [
    SimpleNamespace(lati=16.5, longi=81.25),
    SimpleNamespace(lati=17.5, longi=81.75),
]
print(map_context(landmarks))
# {'latt': 17.0, 'lonn': 81.5}
```

The helper preserves the template keys `latt` and `lonn`. Empty input yields `None` for both fields so a missing location stays distinct from the valid point (0, 0). Invalid or non-finite coordinates raise `ValueError`. The arithmetic mean is intended for nearby markers.

The seller excerpt references `settings.GEOCODING_API_KEY`. Keep any real key outside version control. The example and test suite require no API key, network access or database.

## Run the tests

From the repository root, use Python 3.12 or 3.13. The suite uses only the standard library.

```sh
python -B -m unittest discover -s tests -v
```

[GitHub Actions](.github/workflows/tests.yml) runs the suite on both Python versions for pushes to `main` and pull requests.

- [View tests](tests/test_views.py) restore indentation for seven selected single-block functions and simulate Django's ORM, rendering and redirects. The decorator check verifies declarations only. It cannot confirm runtime access control.
- [Location tests](tests/test_locations.py) exercise the standalone module with synthetic landmarks and geocoding responses, including missing data and invalid coordinates.
