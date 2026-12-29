"""Checks the address search and the lot lookup without the internet.

The saved replies are the city's own, for public buildings. The odd cases are made up here.
"""

import io
import json
import logging
import os
import urllib.error
import urllib.parse
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from zonara import api, city_map
from zonara.addresses import BadAddress, find, understand
from zonara.city_map import CityMapError
from zonara.keep import MOST, SECONDS, Keep
from zonara.lots import NoLot, find_lot, to_degrees

HERE = Path(__file__).parent
SAVED = json.loads((HERE / "city" / "replies.json").read_text())
PLACES = json.loads((HERE / "city" / "expected.json").read_text())
BALLARD = 601574
WHITE_CENTER = 209631  # a library outside the city limits
BOAT_STREET = next(
    row["attributes"]["MAF_ID"]
    for reply in SAVED.values()
    for row in reply["features"]
    if row["attributes"].get("MAF_ADDRESS") == "1431 NE BOAT ST" and "MAF_ID" in row["attributes"]
)
PIN = "0000000001"


class Service:
    """Stands in for the internet. `faults` are used up first, one for each request."""

    def __init__(self, answer):
        self.answer, self.faults, self.asked = answer, [], []

    def __call__(self, request, timeout):
        assert timeout == city_map.SECONDS
        layer = request.full_url.split("/")[-4]
        self.asked.append(f"{layer}?{request.data.decode()}")
        fault = self.faults.pop(0) if self.faults else None
        if isinstance(fault, Exception):
            raise fault
        reply = fault if fault is not None else self.answer(layer, self.asked[-1])
        return io.BytesIO(reply if isinstance(reply, bytes) else json.dumps(reply).encode())


@pytest.fixture(autouse=True)
def service(monkeypatch):
    """The saved replies. A question that was not saved fails the test."""
    fake = Service(lambda layer, question: SAVED[question])
    monkeypatch.setattr("urllib.request.urlopen", fake)
    monkeypatch.setattr(city_map, "PAUSE", 0)
    monkeypatch.setattr(api, "kept", Keep())
    return fake


client = TestClient(api.app)


# --- The words of an address


@pytest.mark.parametrize(
    ("typed", "text"),
    [
        ("600 Fourth Avenue", "600 4TH AVE"),
        ("  5614  22nd ave. nw, Seattle, WA 98107 ", "5614 22ND AVE NW"),
        ("7364 East Green Lake Drive North", "7364 E GREEN LAKE DR N"),
        ("600 4th ave apt 3", "600 4TH AVE"),
        ("2000 Martin Luther King Jr Way S", "2000 M L KING JR WAY S"),
        ("8521A Midvale Ave N", "8521A MIDVALE AVE N"),
    ],
)
def test_an_address_is_written_like_the_city_writes_it(typed, text):
    assert understand(typed).text == text


def test_the_unit_and_zip_code_are_kept_apart():
    search = understand("600 4th Ave #12, Seattle 98104")
    assert (search.text, search.zip, search.left_out) == ("600 4TH AVE", "98104", "#12")


@pytest.mark.parametrize(
    "typed",
    ["", "   ", "Seattle", "4th Ave", "600", "600 4th' OR '1'='1", "600 %", "ñ" * 40, "9" * 90],
)
def test_what_is_not_an_address_is_refused_without_asking_the_city(typed, service):
    with pytest.raises(BadAddress):
        find(typed)
    assert service.asked == []


# --- The list of matches


@pytest.mark.parametrize("place", PLACES, ids=lambda place: place["name"])
def test_a_public_building_is_found_with_its_lot(place):
    match = next(match for match in find(place["typed"]).matches if match.exact)
    lot = find_lot(match.id).lot
    assert lot.pin == place["pin"]
    assert lot.area_sqft == pytest.approx(place["area_sqft"], abs=1)


def test_an_unfinished_address_gives_a_list_and_no_exact_match():
    found = find("1000 4th")
    assert [match.address for match in found.matches] == ["1000 4TH AVE", "1000 4TH AVE S"]
    assert not any(match.exact for match in found.matches)


def test_another_zip_code_is_not_an_exact_match():
    [match] = find("5614 22nd Ave NW 98101").matches
    assert (match.zip, match.exact) == ("98107", False)


def rows(*rows):
    names = ("MAF_ID", "MAF_ADDRESS", "CITY", "ZIP", "DCLUSTAT")
    return {"features": [{"attributes": dict(zip(names, row, strict=True))} for row in rows]}


def test_no_match_says_why(service):
    service.answer = lambda *_: rows()
    found = find("99999 Nowhere St")
    assert (found.matches, found.outside, found.not_in_use) == ([], False, False)
    service.answer = lambda *_: rows((1, "10 ELM ST", "SHORELINE", "98133", "DRAFT"))
    assert find("10 Elm St").outside
    service.answer = lambda *_: rows((1, "10 ELM ST", "SEATTLE", "98101", "RETIRED"))
    found = find("10 Elm St")
    assert found.not_in_use and not found.matches


def test_part_of_a_word_is_not_a_match(service):
    service.answer = lambda *_: rows((1, "10 ELMWOOD ST", "SEATTLE", "98101", "DRAFT"))
    assert find("10 Elm St").matches == []


def test_a_long_list_is_cut_and_says_so(service):
    many = [(n, f"10 ELM {n} ST", "SEATTLE", "98101", "DRAFT") for n in range(30)]
    service.answer = lambda *_: rows(*many)
    found = find("10 Elm")
    assert len(found.matches) == 20 and found.more


# --- The outline


def square(left, bottom, size, hole=False):
    """In the service's order: an outline runs clockwise, and a hole the other way."""
    right, top = left + size, bottom + size
    ring = [[left, bottom], [left, top], [right, top], [right, bottom], [left, bottom]]
    return ring[::-1] if hole else ring


def town(pieces, under=(PIN,), neighbors=(), site=None, place=(50, 50), county=None, inside=True):
    """A made-up service with one address, on the lot that `pieces` describes."""

    def lot(pin, rings):
        attributes = {"PIN": pin, "ADDRESS": " 1  TEST ST ", "LOT_SQFT": 10000}
        return {"attributes": attributes, **({"geometry": {"rings": rings}} if rings else {})}

    def answer(layer, question):
        if layer == "TRANSPO_MAFDAP_PV":
            point = {"geometry": {"x": place[0], "y": place[1]}} if place else {}
            found = [{"attributes": {"MAF_ADDRESS": "1 TEST ST"}, **point}]
        elif layer == "Development_Sites":
            found = [lot(None, site)] if site else []
        elif layer == "PARCEL_AREA_439":
            found = [lot(PIN, rings) for rings in (pieces if county is None else county)]
        elif layer == "City_of_Seattle":
            found = [{"attributes": {"FEATURE": "land"}}] if inside else []
        elif "Envelope" in question:
            found = [lot(f"{n:010}", rings) for n, rings in enumerate(neighbors, 2)]
        elif "Point" in question:
            found = [lot(pin, None) for pin in under]
        else:
            found = [lot(PIN, rings) for rings in pieces]
        return {"features": found}

    return answer


def area(parts):
    """With the shoelace formula, without the holes."""

    def one(ring):
        pairs = zip(ring, ring[1:], strict=False)
        return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in pairs)) / 2

    return sum(one(outer) - sum(map(one, holes)) for outer, *holes in parts)


def test_pieces_of_one_lot_are_joined(service):
    service.answer = town([[square(0, 0, 100)], [square(100, 0, 100)]])
    lot = find_lot(1).lot
    assert len(lot.parts) == 1 and lot.area_sqft == 20000 == area(lot.parts)
    assert lot.listed_as == "1 TEST ST"
    assert lot.size == (320, 220) and lot.place == (110, 110)  # 60 feet of room on each side


def test_separate_parts_and_holes_are_kept(service):
    service.answer = town([[square(0, 0, 100), square(20, 20, 10, hole=True), square(150, 0, 50)]])
    lot = find_lot(1).lot
    assert sorted(len(part) for part in lot.parts) == [1, 2]  # one of the two parts has a hole
    assert lot.area_sqft == 100**2 - 10**2 + 50**2 == area(lot.parts)


def test_an_irregular_lot_keeps_its_shape():
    """The university's lot on Boat Street comes in 35 pieces, and has many corners."""
    lot = find_lot(BOAT_STREET).lot
    assert sum(len(ring) for part in lot.parts for ring in part) > 40
    assert area(lot.parts) == pytest.approx(lot.area_sqft, rel=0.001)
    assert lot.same_as_city_site is False


CROSSED = [[0, 0], [100, 100], [100, 0], [0, 120], [0, 0]]


@pytest.mark.parametrize(
    "pieces",
    [
        [],
        [None],
        [[]],
        [[CROSSED]],
        [[[[0, 0], [1, 1]]]],
        [[[["a", 0], [1, 1], [2, 0], ["a", 0]]]],
        [[square(0, 0, 100), square(500, 500, 10, hole=True)]],
        [[square(0, 0, 100)], None],  # one good piece is not the whole lot
    ],
    ids=["nothing", "missing", "empty", "crossed", "line", "words", "stray hole", "half missing"],
)
def test_a_missing_or_damaged_outline_is_never_drawn(pieces, service):
    service.answer = town(pieces)
    with pytest.raises(NoLot):
        find_lot(1)


@pytest.mark.parametrize("codes", [(), ("",), (None,), ("162504HYDR",)])
def test_a_road_or_water_is_no_lot(codes, service):
    service.answer = town([[square(0, 0, 100)]], under=codes)
    with pytest.raises(NoLot, match="no lot at this address"):
        find_lot(1)


def test_an_address_outside_the_city_says_so():
    """White Center Library: its mail says Seattle, but King County governs the place."""
    [match] = [match for match in find("1409 SW 107th St").matches if match.exact]
    with pytest.raises(NoLot, match="outside Seattle's city limits"):
        find_lot(match.id)


def test_only_what_the_city_limits_show_is_called_outside(service):
    normal = town([], under=(), inside=True)
    service.answer = normal
    with pytest.raises(NoLot, match="too new") as inside:
        find_lot(1)
    assert "outside" not in str(inside.value)

    def answer(layer, question):
        broken = layer == "City_of_Seattle"
        return {"error": {"code": 400}} if broken else normal(layer, question)

    service.answer = answer
    with pytest.raises(NoLot, match="on a road, on water or outside Seattle"):
        find_lot(1)


def test_an_address_without_a_place_has_no_lot(service):
    service.answer = town([[square(0, 0, 100)]], place=None)
    with pytest.raises(NoLot, match="no place"):
        find_lot(1)


def test_the_user_picks_between_two_lots(service):
    service.answer = town([[square(0, 0, 100)]], under=("0000000002", PIN, PIN))
    answer = find_lot(1)
    assert answer.lot is None
    assert [choice.pin for choice in answer.choices] == [PIN, "0000000002"]
    assert find_lot(1, PIN).lot.pin == PIN
    with pytest.raises(NoLot, match="not at the address"):
        find_lot(1, "0000000009")


def test_neighbors_are_cut_at_the_edge_and_damaged_ones_left_out(service):
    around = [[square(100, 0, 500)], [CROSSED], None]
    service.answer = town([[square(0, 0, 100)]], neighbors=around)
    lot = find_lot(1).lot
    [[ring]] = lot.neighbors
    assert max(x for x, _ in ring) == lot.size[0]


@pytest.mark.parametrize(
    ("site", "same"),
    [(square(0, 0, 100), True), (square(0, 0, 120), False), (CROSSED, None), (None, None)],
)
def test_the_building_departments_outline_is_compared(site, same, service):
    service.answer = town([[square(0, 0, 100)]], site=[site] if site else None)
    assert find_lot(1).lot.same_as_city_site is same


HALF = [[0, 0], [0, 100], [50, 100], [50, 0], [0, 0]]
CORNER_CUT = [[0, 0], [0, 1000], [1000, 1000], [1000, 10], [990, 0], [0, 0]]


@pytest.mark.parametrize(
    ("size", "county", "same"),
    [
        (100, [[square(0, 0, 100)]], True),
        (100, [[square(1, 0, 100)]], True),  # the two maps never agree to the inch
        (20, [[square(0.6, 0, 20)]], True),  # also on a townhouse lot, where 6% is outside
        (100, [[HALF]], False),  # split
        (100, [[square(0, 0, 100)], [square(100, 0, 100)]], False),  # joined with another lot
        (100, [[square(0, 0, 100), square(20, 20, 30, hole=True)]], False),
        (100, [[square(4, 0, 100)]], False),  # redrawn
        (1000, [[CORNER_CUT]], False),  # less than 0.01% of the area
        (100, [], False),  # the county ended this parcel number
        (100, [[CROSSED]], None),
        (100, [None], None),
    ],
)
def test_a_newer_county_outline_is_noticed(size, county, same, service):
    service.answer = town([[square(0, 0, size)]], county=county)
    lot = find_lot(1).lot
    assert lot.same_as_county is same
    assert lot.area_sqft == size**2  # the drawing stays the city's


@pytest.mark.parametrize(
    ("x", "y", "latitude", "longitude"),
    [  # the service's own answers for the same addresses with outSR=4326, on 28 December 2026
        (1271287.8930358142, 223827.08298304677, 47.60377354372604, -122.32970668965754),
        (1258331.7499848902, 248188.5309792161, 47.669843889983255, -122.38420423367064),
        (1275650.7891656458, 240550.92617571354, 47.649844478795686, -122.31332841787021),
        (1272751.4868934005, 251947.26099455357, 47.680928029876156, -122.32598580863554),
    ],
)
def test_the_map_grid_is_turned_into_degrees(x, y, latitude, longitude):
    assert to_degrees(x, y) == pytest.approx((latitude, longitude), abs=1e-8)


# --- When the service fails


def http(code):
    return urllib.error.HTTPError("https://example.org/secret", code, "", {}, io.BytesIO())


BUSY = {"error": {"code": 429, "message": "secret"}}
TIMEOUTS = [TimeoutError(), urllib.error.URLError(TimeoutError())]


@pytest.mark.parametrize("fault", [*TIMEOUTS, http(503), http(429), BUSY, ConnectionResetError()])
def test_a_short_outage_is_tried_once_more(fault, service):
    service.faults = [fault]
    assert find("5614 22nd Ave NW").matches
    assert len(service.asked) == 2


@pytest.mark.parametrize("fault", [*TIMEOUTS, http(500), BUSY, ConnectionResetError()])
def test_a_long_outage_is_not_tried_forever(fault, service):
    service.faults = [fault] * 9
    with pytest.raises(CityMapError):
        find("5614 22nd Ave NW")
    assert len(service.asked) == city_map.TRIES


@pytest.mark.parametrize(
    "reply",
    [
        http(404),
        {"error": {"code": 400, "message": "secret"}},
        b"<html>",
        b"[]",
        {},
        {"features": [{}]},
        {"features": [], "exceededTransferLimit": True},
        {"features": [], "spatialReference": {"wkid": 4326}},
        b" " * (city_map.MAX_BYTES + 1),
    ],
)
def test_a_wrong_reply_is_an_error_and_not_tried_again(reply, service):
    service.faults = [reply]
    with pytest.raises(CityMapError):
        find("5614 22nd Ave NW")
    assert len(service.asked) == 1


def test_a_lot_is_still_drawn_without_its_surroundings(service):
    normal = town([[square(0, 0, 100)]], neighbors=[[square(100, 0, 50)]], site=[square(0, 0, 100)])

    def answer(layer, question):
        optional = ("Development_Sites", "PARCEL_AREA_439")
        broken = "Envelope" in question or layer in optional
        return {"error": {"code": 400}} if broken else normal(layer, question)

    service.answer = answer
    lot = find_lot(1).lot
    assert (lot.neighbors, lot.same_as_city_site, lot.area_sqft) == ([], None, 10000)
    assert lot.same_as_county is None  # not known, which is not the same as unchanged


# --- The API


@pytest.mark.parametrize(
    ("fault", "status", "problem"),
    [(TimeoutError(), 504, "city_slow"), (http(503), 503, "city_unavailable")],
)
def test_an_outage_has_a_clear_message_and_is_not_remembered(
    fault, status, problem, service, caplog
):
    caplog.set_level(logging.INFO, "zonara")
    for path, question in [
        ("/addresses", {"text": "5614 22nd Ave NW"}),
        ("/lot", {"address_id": BALLARD}),
    ]:
        service.faults = [fault] * city_map.TRIES
        reply = client.post(path, json=question)
        assert (reply.status_code, reply.json()["problem"]) == (status, problem)
        assert "try again" in reply.json()["detail"]
        assert "secret" not in reply.text + caplog.text and "arcgis" not in reply.text
        assert client.post(path, json=question).status_code == 200


def test_the_same_question_goes_to_the_city_once(service, caplog):
    caplog.set_level(logging.INFO, "zonara")
    first = client.post("/addresses", json={"text": "5614 22nd Ave NW"})
    asked = len(service.asked)
    again = client.post("/addresses", json={"text": " 5614  22ND ave nw"})
    assert first.json() == again.json() and len(service.asked) == asked == 1
    assert again.headers["cache-control"] == "no-store"
    lines = [json.loads(record.message) for record in caplog.records if record.name == "zonara"]
    assert [line["from_memory"] for line in lines] == [False, True]
    assert "22ND" not in caplog.text.upper()  # an address never gets into the log


def test_bad_questions_and_lots_that_do_not_exist(service):
    assert client.post("/addresses", json={"text": "hello"}).status_code == 422
    assert client.post("/addresses", json={"text": "1 " + "A" * 200}).status_code == 422
    assert client.post("/lot", json={"address_id": 0}).status_code == 422
    assert client.post("/lot", json={"address_id": 1, "pin": "1' OR 1=1"}).status_code == 422
    assert service.asked == []
    service.answer = town([], under=())
    reply = client.post("/lot", json={"address_id": 1})
    assert (reply.status_code, reply.json()["problem"]) == (404, "no_lot")


def test_answers_are_kept_for_an_hour_and_only_so_many():
    now = [0.0]
    keep = Keep(clock=lambda: now[0])
    assert keep.get("a", lambda: 1) == (1, False)
    now[0] = SECONDS - 1
    assert keep.get("a", lambda: 2) == (1, True)
    now[0] = SECONDS
    assert keep.get("a", lambda: 2) == (2, False)
    for number in range(MOST):
        keep.get(number, lambda: 0)
    assert len(keep.answers) == MOST and "a" not in keep.answers


def test_the_browser_tests_use_real_answers_from_this_api():
    """After a change on purpose: SAVE_CITY=1 python -m pytest tests/test_lots.py"""
    if os.environ.get("SAVE_CITY"):
        FOR_BROWSER.write_text(json.dumps(browser_answers()) + "\n")
    assert json.loads(FOR_BROWSER.read_text()) == browser_answers()


FOR_BROWSER = HERE.parent / "web" / "e2e" / "city.json"


def browser_answers():
    return {
        "matches": client.post("/addresses", json={"text": "1000 4th"}).json(),
        "one": client.post("/addresses", json={"text": "5614 22nd Ave NW apt 2"}).json(),
        "library": client.post("/lot", json={"address_id": BALLARD}).json(),
        "irregular": client.post("/lot", json={"address_id": BOAT_STREET}).json(),
        "outside": client.post("/lot", json={"address_id": WHITE_CENTER}).json(),
    }
