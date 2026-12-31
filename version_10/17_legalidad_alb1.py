"""ALB1 es un bus: comprueba que se pueda recorrer en los dos sentidos respetando el sentido de las vías."""
import json, math
src = open("10_trazado.py").read(); ns = {"__name__": "x"}; exec(src, ns)
titulo, lista, pts, _ = ns["definir"]()["L8"][0]
for nombre, p in (("ida", pts), ("vuelta", pts[::-1])):
    cam = ns["enrutar"](p, lista, ns["D"])
    d = sum(ns["D"][a][b]["l"] for a, b in zip(cam, cam[1:]))
    otras = {}
    for a, b in zip(cam, cam[1:]):
        x = ns["D"][a][b]
        if x["n"] not in lista: otras[x["n"]] = otras.get(x["n"], 0) + x["l"]
    print(nombre, f"{d/1000:.2f} km", "otras vías:", {k: round(v) for k, v in otras.items() if v > 20})
