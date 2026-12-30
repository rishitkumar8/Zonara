"""Asks the public map services of Seattle and King County. docs/city-data.md has their terms.

Requests are sent as a form, so an address never becomes part of a web address in somebody's log.
"""

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

SERVICE = "https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services"
ADDRESSES = f"{SERVICE}/TRANSPO_MAFDAP_PV/FeatureServer/0/query"
LOTS = f"{SERVICE}/PARCEL_GEO/FeatureServer/0/query"
CITY_SITES = f"{SERVICE}/Development_Sites/FeatureServer/0/query"
CITY_AREA = f"{SERVICE}/City_of_Seattle/FeatureServer/0/query"  # its land and water
COUNTY = "https://services.arcgis.com/Ej0PsM5Aw677QF1W/arcgis/rest/services"
COUNTY_LOTS = f"{COUNTY}/PARCEL_AREA_439/FeatureServer/0/query"

FEET = 2926  # the service's own map grid, NAD83(HARN) / Washington North, in US survey feet

SECONDS = 5  # for one try. The service normally needs less than one
TRIES = 2
PAUSE = 0.5  # seconds before the second try
MAX_BYTES = 5 * 1024 * 1024


class CityMapError(Exception):
    """The service gave no usable answer. The message is only for our log."""

    def __init__(self, kind: str, slow: bool = False):
        self.slow = slow
        super().__init__(kind)


class _TryAgain(CityMapError):
    pass


def ask(layer: str, **query: Any) -> list[dict]:
    """The features that match. An answer that the service cut short counts as an error."""
    form = urllib.parse.urlencode({"f": "json", **query}).encode()
    request = urllib.request.Request(layer, form, {"user-agent": "zonara"})
    for left in reversed(range(TRIES)):
        try:
            return _features(_send(request))
        except _TryAgain:
            if not left:
                raise
            time.sleep(PAUSE)
    raise AssertionError("unreachable")


def _send(request: urllib.request.Request) -> bytes:
    try:
        with urllib.request.urlopen(request, timeout=SECONDS) as response:
            body = response.read(MAX_BYTES + 1)
    except urllib.error.HTTPError as error:
        kind = _TryAgain if error.code == 429 or error.code >= 500 else CityMapError
        raise kind(f"Http{error.code}") from None
    except TimeoutError:
        raise _TryAgain("Timeout", slow=True) from None
    except OSError as error:
        slow = isinstance(getattr(error, "reason", None), TimeoutError)
        raise _TryAgain("Timeout" if slow else "NoConnection", slow) from None
    if len(body) > MAX_BYTES:
        raise CityMapError("TooLarge")
    return body


def _features(body: bytes) -> list[dict]:
    try:
        reply = json.loads(body)
        if "error" in reply:  # sent with the status 200
            code = int(reply["error"].get("code", 0))
            raise (_TryAgain if code == 429 or code >= 500 else CityMapError)(f"Service{code}")
        features = reply["features"]
        if reply.get("exceededTransferLimit"):
            raise CityMapError("CutShort")
        # Points and lots must be in the grid that we asked for, or every distance would be wrong.
        grid = reply.get("spatialReference", {}).get("wkid", FEET)
        if grid != FEET or not all(isinstance(f["attributes"], dict) for f in features):
            raise CityMapError("OtherGrid" if grid != FEET else "BadReply")
    except (ValueError, KeyError, TypeError, AttributeError):
        raise CityMapError("BadReply") from None
    return features
