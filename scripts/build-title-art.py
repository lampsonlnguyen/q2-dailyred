#!/usr/bin/env python3
"""Build the bundled title image using only the Python standard library."""
import base64
import hashlib
import struct
import sys
import zlib
from pathlib import Path

DATA = (
    "eNqtmj3INN1Zx/eZe2d2dnee3TkzOzM758yZaWxTWdgIkiKQlwRF0giCKHZ+oE0kWFiIEVIFURFF3iYpAmlESJXGSsRCSKXY"
    "WamgQRKwsfH/v65zZmY/7vt9w/uc597d+Ty/6/tcs/v894//78f//NEP/vEH//p3X/3Lf/jRd//m73/tb//3l7/7X9/5+ONf"
    "/fZ/fOVbP/zFj//n5//6R1/+q3//6M9/+MU/+8/v/dEf/PHX/+Krv/+nv/U7X//yN//t89/4l1/6zT/56d/7/j/9zM/99pd+"
    "5Utf+d0vfPTrP/ULf/i5n/0N+7mvpc3XTqtxDh/n8/rgWU7osXgKH3JsGXpBvOp0ejLvm+N8fnpwNX+4Rgn8t5DPcf/JFM9n"
    "vldzmeYWfm+NlUrCjOdv4I+b5yDzeu5lZ18U2+32uBZVDXo+v2Gv2SynNy+80fZex9N5u9GxP59uTr0xZzR9tNCn8S8vVh1X"
    "AkX2Zrt9tPJ84NZN5+VYURQ3FnvDWHvBZPMV22w7o/F6f37iX3knY6WDfBbHU9M0XTeMYzefLI7F85gPbNDDLoEbeQl7u83O"
    "r1is67qmWGKeGgLbTdM4DLYep0sk4eC5eObzZlYzHjtm23lk2W6t35rdDNM4jhecDDbGVjOCW5bvOMYpCt2NuPTyMMs5S7LN"
    "PVz4sMM+O+AK2vBR9aI4dBMg0wjdm6YooEXTnIZJwRjlNBzIOxfd+PKuHIf7cnOeyTTxXVAVVA82xBgXJgYcWECicQLCDhM2"
    "Ju7xuhs4jH06UsoBu7hurXqxxNUjHJgGfjqPfckbm8C8MJiG5tiBMwqnnsYaek22LMfSTlOt6L4fxmmgUF1DE+EKxMcSd8dt"
    "CKg47tBQ5NxQu3d26jJa9Sh2GLE79dRNKKM6WDW209APJdXu35X4G22PQ+NgxTCMz1NxEG/Aqgit7AmcaMTNNHRjcB+iCzfD"
    "DjVs2KtxLV+kUpI+wDEEHgwgd+NCW7+U9EpzgMOaYyGVgKgMyQQzZCv2KJr00zTIHJixv16vLkwpczoRYbSqfGnVABhT0JzX"
    "qZCElyLsMEIreON0Ph41i86nuypfXEYbFNFPxNHLlfR+gfdC8XpBzwt7OrloZnhvx9HzE6/hJUThiB2E/ohovNzk/rIdo3bQ"
    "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"
    "0P8fj881ew=="
)
def main():
    compressed = base64.b64decode(DATA, validate=True)
    assert hashlib.sha256(compressed).hexdigest() == "d856fbcfdcae29eaf2b7d10c72c0390bee72338ea01d898bdf76b23b9f6d7b59"
    raw = zlib.decompress(compressed)
    assert len(raw) == 96 + 125 * 107
    palette = []
    for r, g, b in zip(raw[:96:3], raw[1:96:3], raw[2:96:3]):
        palette.append(struct.pack("<H", ((r >> 3) << 11) | ((g >> 2) << 5) | (b >> 3)))
    pixels = raw[96:]
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(b"".join(palette[pixels[(y * 107 // 320) * 125 + x // 3]]
                             for y in range(320) for x in range(375)))
if __name__ == "__main__":
    main()
