"""Self-check for the licence rule. Run: python -m tests.test_licences"""
from semblo.licence_report import classify_licence

CC = "http://creativecommons.org/"

KEPT = {
    CC + "licenses/by/4.0/": "CC BY",
    CC + "licenses/by-sa/3.0/us/": "CC BY-SA",
    CC + "licenses/by-nc/2.5/": "CC BY-NC",
    CC + "licenses/by-nc-sa/3.0": "CC BY-NC-SA",
    CC + "licenses/by-nd/2.0/uk/": "CC BY-ND",
    "https://creativecommons.org/licenses/by-nc-nd/4.0/": "CC BY-NC-ND",
    CC + "publicdomain/zero/1.0/": "CC0",
    CC + "publicdomain/mark/1.0/": "Public Domain",
    CC + "licenses/publicdomain/": "Public Domain",
}
EXCLUDED = [
    CC + "licenses/sampling+/1.0/",
    CC + "licenses/nc-sampling+/1.0/",
    "http://artlibre.org/licence/lal/en",
    "http://freemusicarchive.org/music-sharing",
    "http://example.com/?x=" + CC + "licenses/by/4.0/",
    CC + "licenses/by/",
    "",
    float("nan"),
    None,
]

for url, code in KEPT.items():
    assert classify_licence(url) == code, url
for url in EXCLUDED:
    assert classify_licence(url) is None, url
print("licence rule OK")
