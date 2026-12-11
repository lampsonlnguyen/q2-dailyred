#!/usr/bin/env python3
"""Build the bundled title image using only the Python standard library."""
import base64
import hashlib
import struct
import sys
import zlib
from pathlib import Path

DATA = (
    "eNrtWjurLFkZPfU43V11+1R19d5dXbXr3lMiCCaCGAhiKuI4KpoYmBmJZgaCYGAk+gcGZ0bRQAfETFMxFHNBM1NF1ECdYcDI"
    "tda3q7r7PPo+MTrfOd21ux57fWt9j139ePdvP//tH/7++9+88+av//TVX/33K7/815ffef9LP/vL13/65y/85L3P/ei9z739"
    "j9fffvf1t/D/79d+/P5n33r3tTf/89pbf/3B99/41je+85kf/uuL3/zFp9745ye/98ePfft3H/7idz/6kc+3H/p0+8FPtOPH"
    "yw98bQdrmp1sb8972x7ZXvv22uCvqWuNzHZlwZddFy/fFbVmtGnslN1dM96xe7rqcNbOgHb2t9vX+76foTHo+z7IGl6Io93E"
    "ZvZ7dx+dm/7MnHSsruumnnlz76IfwxBqHSjqeh2C9z5NL/xYyE140R+mvYG8v71rOrKodkmS7Qx2v6+hXwdWfS1UwG0geDcG"
    "AAXw7Xra6C9kQ+j3dbMIeDn2i1O8W8rGCEZjkJJoCwlcF11fdyNojR1wC8mL/4HTpyMOjMEPPgA8vbjwGAAef0OKA92+3uyP"
    "1I8QEXu/z5Kk2HNXExXPJvAkI09wHoFFIAZVcRXUBf+x/yIlZ7hB+DGFC97LI5w4jmFfQLtm09xB/VIoubwDfpPneXKwHGkE"
    "gn6UpuDk/RAuEFjggSOw/MWQ0gvSHHlmyjGeBrzAkZQyKPhlMZMW/ypiE6WB7Y+BjftKsN7AgUZSjCwnBhCJ+mGge6GWm3wg"
    "9S68wGEjspBqoTQ2u5P0n1EE3myqhZhnlB4iLMpyDBGL8Uy984MmHkZt+Dx4Ae73kblp4yWIl0bpRYDXqMGIjS14HphyT2MO"
    "FXm+313mhSqq7kd3EQ2k28xlXpIaudS8AmjdTOCjnSDYYNpfSK0QovKY90TjCN5MPWnqCTWnvEgtqxw0SbJZ0hCoveXWuEdF"
    "WCiCaSV9dGJKtbAZI3iV3wivVG+sw5o6UaI6cE6RuPAroCOgA5JrHJDe9kQL6Ggj6yxwr2fx4SJmgcqP5T+OCDqgd0WW3Am+"
    "q5qTYgR4rwryyrlRc/MJ9Yc0TtqQjeo94G2Vxa4zzgZcJawqsas182YDVfMsz+lDNoGDcrVh2jWHRQZeqKRVxczpUZeoh49j"
    "FlwiLwK6AacJagU1XHPJGEJ0QKWxRaO0tG6qSt1zDw/2kCFXkwHuZoNHM2M30p3gvWbquzFJ2jZJsEncmGEYsMV/wGhMsrHN"
    "MpzpeAoaIzov5UAWBtGummgV54YCjZZHelU1mzXhDTzyp+6gvNuPbNodKV1nydgi+0KSETyDJ+PYskDhDPYPiiTAsejWO8Gb"
    "5iBGD4QgnW1ItTdW6txyX1VVEmMnyljTuHzXoxiSLzwQeMYSEHiSwa0sy6IIe5OvZhRCLXKW0JzZVK7EEKP1WvgYVRYYxgYe"
    "4tpe8dIyEyy2gbkSIDFwnMChSEvmwIYYDpGA36II+P0kdyPmG0yOR2XYhJTg2IFDcq6ycxut5bEIGYSEUOPQThnNjEWWjQo1"
    "Y44n+NeiqufqrUWnMabCkegTOsZMNqCuhVvFnLPVzkrAmg5rrduzpjrcM2GxdQ49Zsd1FmmhGMmpvj5ZSBlfyyVNLYUprdQh"
    "MqA3EXxnKTd1nGZjiQHquHcCkdoMS67WzXoXdzQILm+w+j5WllKL8zOM1ZTxFvnY6Y04xV6vBc98w/Ok1mSbXVGUm7kXYeZy"
    "AVsfc8S+oijqk12NwJv5lU1fmStTBhC8XFeTSRA4s2mOM6Y5tt0zWEztal5AGhN5yixuAQOTB5UdU+Xh5eamXR3ZZrNpzps6"
    "VzU1l6aJWTVhX11VhmzYpbGnJ5hbR87a5rxx4o3qiHyazZUNq0j9Cu6V5SS4lF+bDOu7iN+e/KxxCrAr6Saz62qti4we28pm"
    "TXBZuS4PyOD+8uBr1bCmZZwos80N6CvoP4OXcYuTJ22unoZenTNbrcRiEkKcVdU8GFGNt56ueNg6X/UMUX9aTjRHCgGyoZ42"
    "Kw4R2zSP4Ar65orpcXW1fmnwK4XaXth8Yk+qVxEVj7iZJFhv7OhLWBUfpu2cWesJfMYuy2K65ujM+fwXKrW1pRmybl3GjCql"
    "fZQ9RmO3QZ9URZQzPLk/FfzUrk7NVspKfgi7ikknRRFYzd4s+F6hatblgbu59nzgt/OdLK+MUyQi2hwj+coSmVXanezeQMup"
    "5p4X+25vJuDy0E6mYbFZXE5vnnJ+xsHoF2V5OPU5uN7qAqrbE8CyPJ778uQ2Pt/heGHoRcy8c/aMCth0B+jCrm1uvInIuW4L"
    "vSiKSYKXs4jdNGXTxAnj1DffGyeQvjjYU+YtztvEUdi5AjvTot16Y443Evv14fLipczSh6NdFLbZHx1O7rAckS9ekQka958H"
    "ckVzFlwfCpWvCr6oF0A8nvspzPO8eIXYt4jtYtwJJTnyGRfA9StDbha33pUT7XLBo4tFUedZBkDCxl3PZsXR8z1nXOb5fXHN"
    "44XRiefAjYb3CmfRizy7L6yLl7RH/HjMPzorTo0A5hmg9FlXvtD4BWjeos2Pe1Pvnx4eQBmakmnxKqwldpoO/eL/bMWj1SoM"
    "kn0Iq+32Vc9fn9Fn5Rwo8wNZ/qepc8tXSi1PsnsObVdtiuwBeDS8Sl33IvBK+3wRsz83W8SOc2eoszRVAbnr68EP19epuoZz"
    "7aP8RcBv2Vyd+exfPHsh1jIHaJoDcSqRPhU9vznO77ZFfOQHNWiXrc+iZyiyIb1IEfU0LleuzY8ATmZb3BzMIPfD37LtAIws"
    "lQMIOittEHYK3V3o8suzc76MLXISJ4y4QvJrPBQCWOaG/kVnvtxun3LC0iHMznkXw+4eB0TdZZTcBx5pV6vli0Fvu+7MCcsV"
    "MBlhz4/+pjDbSLVG9MGlbrW9vB/kzt3bjuB9dy/5Fl2FYSZEFmXPWlpMv8zBLX4+iQBs74Huum55BzSw+d/1/d2yWYGlSQaV"
    "mXEqrlYfgreGjd0+hEEtAGl/Nz/M353osqRDnfB58MbRiO3FNUt8AO1Ya26lDT+FTj0zTuA6L3Q3KS+3WwUW6h7YX3YGvTX4"
    "jl9RdtvLyxuaZ0or9BVmtUU8YmcSIPX8QjUM8hEBaFczwKMuQuipp7odw7udKE/H5JsOb5dyUE6uVF/EZ8gzWkptWXPwxULC"
    "kPvBGi0/lF1ZFkfkOFBku86+hjXsbj4QwyL8XqfQyVjcIDhEN5xau7R2w3VMfXYZZyXPEMRpuyNyc2j7OdBby7btFPuu7w7G"
    "MwNnI4IfxNvqXEsq13OLsyEOLDovFcKMbY++M5SIsz3WY06HE+uhLaT2THCHdGOu+8wWEm/g1y7SJvpgAaAmAWU4CdodYx+w"
    "TIX+KNz9MW3Ek12Nojvm+nF/G0QdT+oxAoSjrDoDH5K07QXSR1KRbpR++v59Qjx50bVaQdwQQ66h1ZwMuFjRr+Oq5iZwBoaK"
    "6AsRrPKHCbeWyjPMqeGE1WoWv3Wxg3uLeSp0Rd9aCb+5vxZxNRmGOvjMVh6Ef0is4cxq9ucMyCs+VlYPE0nGVmWeWp1zSbVe"
    "ggNP/NTgrMP5KIHnkF8/Jd7UfQZo2wjeZ1SaYj+OxZ2kTDjFP9Wyknm5InnZ25X5GvC+Uk4lWO/uwe2OkUV4FZVfts4qWm1N"
    "xJBwElX5Pi1q8b4mswxnh8u0xCBAiXnl7kTvIlcbcIgB0ft21bWqKmJnUxyhoCRwUzwys/jCijsx79jtMmt2qNV7A2zIXR8H"
    "sGUf8I7Aq3RVUlpEqbTY+aA7RqywE3iaTugUWz47La/ifZN6xOn7CGdyT+htCH2rOxbqOiWZfZ3omM+Whke/LfEmg+Pblyg1"
    "x3CLQ4zabhUs65cW345se4uwQt22B/BBqSSxxdwosrac3bu4kKWT8fvsqcKYZ9ZwpqGot5hU7FrD4xDckVq9AtCFsFwtFe6g"
    "t2Exy9Th5oXFaUljWfmDBWcJ4izPLOPU6C38RA9B3MKksKm9xF6KwR/hgHXXBQPX/SgnHXwcIXVMj0yAM3MXLNdF18UAqMXp"
    "GmIPnFSqtqa7UmxJlekKhQlk3XJa3atF5Qd2dPX3wUdFvZr4ZInmN6ljuqvhDFOzC/xJE4IpYgZG8OVSvzqi+NzySe0y6B5Z"
    "RcYZzZOgtdVkju+PfWwozsVbGd1mxRYXYizs9go3Oz3BKTdVWEJ0gS/bdhmipWqWnDwIjbMY9mCN08ekT7M0FptCLGUHIscl"
    "dYjtxvzgymAAS7oA9fHg7y8Y68liK82GEMHiBlM8DoZNeNbRLLsb7FOCyb2gNWbQvY2KLliPlH9hZWKD7Uqv+xnbUsqRuu6S"
    "WTFZJB4T3Nlef6K7btp9iCorAipRuUo9MtNMv5UKSq8x9I+PbBgez+/4MQxxG18/0Yv48slwbI9vbx7P19mVNj7C4tM17cn1"
    "bXtydseT8+ee7rvrsHY/ebAHe7AHe7AHe7AHe7AHex77H95rmzs="
)
def main():
    compressed = base64.b64decode(DATA, validate=True)
    assert hashlib.sha256(compressed).hexdigest() == "5add91f72e374a6ed71ea58bc9138da33a91db240045cd22f36c4e06aa19cf13"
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
