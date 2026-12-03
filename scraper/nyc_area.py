"""New York City metro area: which listing locations count for the 📍 NYC area filter.

To add or remove a place, edit NYC_AREA_PLACES below (state abbreviation -> lower-case
city/town names, as they appear before the comma in "Rahway, NJ").

Rules:
- A listing is in the NYC area if ANY of its locations is (multi-location jobs count).
- Pure "Remote" / "Remote in NY" and statewide ("State of New Jersey") locations do not count.
- Cities must come with their state, so "Summit, NJ" counts but "Madison, WI",
  "Bridgewater, MA" or "York, PA" don't. The only state-less names accepted are the
  unambiguous names in NO_STATE_NEEDED (some ATSs, e.g. Regeneron's, send just "TARRYTOWN").
"""

from __future__ import annotations

import re

NYC_AREA_PLACES: dict[str, set[str]] = {
    # Five boroughs + Long Island + Westchester / Rockland / lower Hudson Valley
    "NY": {
        # New York City
        "new york", "new york city", "nyc", "manhattan", "brooklyn", "bronx", "the bronx", "queens",
        "staten island", "long island city", "astoria", "flushing", "jamaica",
        # Long Island
        "long island", "hauppauge", "melville", "uniondale", "garden city", "mineola", "lake success",
        "new hyde park", "manhasset", "great neck", "stony brook", "cold spring harbor", "upton",
        "hicksville", "bethpage", "port washington", "plainview", "westbury", "valley stream", "hempstead",
        "huntington", "islandia", "ronkonkoma", "bohemia", "smithtown", "commack", "farmingdale",
        "syosset", "jericho", "woodbury", "brentwood", "amityville", "copiague", "babylon", "islip",
        "central islip", "east meadow", "oyster bay", "glen cove", "edgewood", "yaphank",
        # Westchester / Rockland / Hudson Valley
        "tarrytown", "sleepy hollow", "white plains", "yonkers", "valhalla", "purchase", "harrison",
        "armonk", "rye", "rye brook", "new rochelle", "mount vernon", "elmsford", "ardsley",
        "dobbs ferry", "hawthorne", "pleasantville", "mount kisco", "yorktown heights", "ossining",
        "peekskill", "scarsdale", "port chester", "pearl river", "orangeburg", "nanuet", "suffern",
        "nyack", "valley cottage", "chestnut ridge", "tuxedo", "tuxedo park",
    },
    # Northern & central New Jersey pharma/biotech corridor (through Princeton/Trenton)
    "NJ": {
        "jersey city", "newark", "hoboken", "secaucus", "west new york", "kearny", "harrison",
        "fort lee", "englewood", "englewood cliffs", "teaneck", "hackensack", "paramus", "montvale",
        "mahwah", "franklin lakes", "ramsey", "allendale", "woodcliff lake", "park ridge",
        "rahway", "kenilworth", "union", "elizabeth", "linden", "clark", "cranford", "carteret",
        "summit", "summit west", "new providence", "murray hill", "berkeley heights", "florham park",
        "madison", "morristown", "morris plains", "parsippany", "whippany", "east hanover", "hanover",
        "cedar knolls", "livingston", "nutley", "clifton", "wayne", "little falls", "totowa",
        "fairfield", "basking ridge", "bedminster", "bridgewater", "raritan", "branchburg",
        "somerville", "somerset", "franklin", "warren", "bound brook", "piscataway",
        "new brunswick", "north brunswick", "east brunswick", "south brunswick", "edison", "iselin",
        "woodbridge", "avenel", "metuchen", "south plainfield", "dayton", "kendall park",
        "monmouth junction", "cranbury", "plainsboro", "princeton", "princeton junction",
        "west windsor", "lawrenceville", "ewing", "pennington", "hopewell", "titusville", "skillman",
        "trenton", "hamilton", "holmdel", "red bank",
    },
    # Southwestern Connecticut (Fairfield County)
    "CT": {
        "stamford", "greenwich", "old greenwich", "cos cob", "riverside", "norwalk", "ridgefield",
        "danbury", "westport", "wilton", "darien", "new canaan", "fairfield", "bridgeport",
        "trumbull", "shelton", "stratford", "bethel", "brookfield", "newtown", "weston", "easton",
    },
}

# Names accepted even without a state: NYC itself (a bare "New York" is how ATSs write the
# city; the state shows up as "State of New York") plus area towns with no common
# namesake elsewhere in the U.S. Don't add names like Summit, Madison, Princeton or Newark.
NO_STATE_NEEDED = {
    "new york", "new york city", "nyc", "manhattan", "brooklyn", "the bronx", "long island city",
    "staten island", "tarrytown", "sleepy hollow", "valhalla", "white plains", "hauppauge",
    "parsippany", "rahway", "kenilworth", "florham park", "basking ridge", "berkeley heights",
    "plainsboro", "hoboken", "jersey city", "raritan", "mahwah", "piscataway",
}

_STATE_ABBR = {"new york": "NY", "new jersey": "NJ", "connecticut": "CT", "ny": "NY", "nj": "NJ", "ct": "CT"}
_US = {"united states", "united states of america", "usa", "us", "u.s.", "u.s.a."}


def _norm_city(city: str) -> str:
    city = re.sub(r"\s+", " ", city.lower()).strip(" .")
    city = re.sub(r"\s+(township|twp\.?)$", "", city)  # "Bridgewater Township"
    return city


def location_in_nyc_area(loc: str) -> bool:
    """'Tarrytown, NY' / 'Rahway, NJ' / 'Stamford, CT' / 'New York' -> True;
    'New Haven, CT' / 'York, PA' / 'Rochester, NY' / 'Remote' / 'State of New York' -> False."""
    if not loc or re.search(r"\bremote\b|\bvirtual\b|\bstate of\b|\bstatewide\b", loc, re.I):
        return False
    s = re.sub(r"\b\d{5}(-\d{4})?\b", "", loc)  # zip codes
    parts = [p.strip() for p in s.split(",") if p.strip()]
    while parts and parts[-1].lower() in _US:
        parts.pop()
    if not parts:
        return False
    if len(parts) == 1:
        return _norm_city(parts[0]) in NO_STATE_NEEDED
    state = _STATE_ABBR.get(parts[-1].lower())
    if not state:
        return False
    return _norm_city(parts[0]) in NYC_AREA_PLACES[state]


def in_nyc_area(locations: list[str]) -> bool:
    return any(location_in_nyc_area(l) for l in locations)
