"""Coordinate helpers for nearby property landmarks. No network required."""
from math import isfinite
from statistics import fmean


def _point(latitude, longitude):
    try:
        lat, lon = float(latitude), float(longitude)
    except (TypeError, ValueError, OverflowError) as error:
        raise ValueError("Expected numeric coordinates") from error
    if not (isfinite(lat) and isfinite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
        raise ValueError("Coordinates out of range")
    return lat, lon


def property_center(records):
    """Return the average of nearby markers, or None for a property with no markers."""
    points = [_point(row.lati, row.longi) for row in records]
    if not points:
        return None
    return fmean(p[0] for p in points), fmean(p[1] for p in points)


def map_context(records):
    center = property_center(records)
    lat, lon = center if center is not None else (None, None)
    return {"latt": lat, "lonn": lon}


def geocode_point(payload):
    """Read the first result from a decoded geocoding response."""
    if payload.get("status") != "OK" or not payload.get("results"):
        return None
    try:
        location = payload["results"][0]["geometry"]["location"]
        return _point(location["lat"], location["lng"])
    except (KeyError, TypeError, IndexError) as error:
        raise ValueError("Incomplete geocoding result") from error
