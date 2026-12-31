"""Códigos públicos de las líneas. Internamente los scripts siguen usando L1..L7."""
import re

CODIGO = {"L1": "M1", "L2": "TVF1", "L3": "TVB1", "L4": "TVB2", "L5": "TVG1", "L6": "L6", "L7": "L7", "L8": "TVB3"}


def cod(texto):
    return re.sub(r"\bL([1-8])\b", lambda m: CODIGO["L" + m.group(1)], texto)
