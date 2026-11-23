"""Deja las etiquetas comunes iguales en los repos de la organización.

Uso:
    python etiquetas/sincronizar.py                 # todos los repos, salvo repos_fuera
    python etiquetas/sincronizar.py sueleq teclicor # solo esos
    python etiquetas/sincronizar.py --simular       # dice lo que haría sin tocar nada

Qué hace en cada repo:
  1. Renombra las etiquetas antiguas (bug -> tipo:fallo...). Renombrar conserva
     las issues y PR que ya la llevan. Si la nueva ya existe, pasa las issues de
     una a otra y borra la antigua.
  2. Crea o corrige las etiquetas comunes (color y descripción).
  3. Crea las area:* de etiquetas/areas/<repo>.json, si existe, y pone el color
     de área a todas las area:* del repo.
  4. Borra las de GitHub que no sirven (duplicate, wontfix...) si nadie las usa.

No borra nada que esté en uso ni toca etiquetas que no conoce (sin-revision,
las de bots...). Necesita gh con sesión iniciada.
"""
import json
import subprocess
import sys
import urllib.parse
from pathlib import Path

ORG = "Win-Innovacion"
AQUI = Path(__file__).resolve().parent
SIMULAR = "--simular" in sys.argv


def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout


def api(metodo, ruta, **campos):
    if SIMULAR:
        print(f"    (simulado) {metodo} {ruta} {campos}")
        return ""
    args = ["api", "-X", metodo, ruta]
    for k, v in campos.items():
        args += ["-f", f"{k}={v}"]
    return gh(*args)


def etiquetas(repo):
    salida = gh("api", "--paginate", f"repos/{ORG}/{repo}/labels?per_page=100",
                "-q", '.[] | [.name, .color, (.description // "")] | @json')
    return {n: (c, d) for n, c, d in (json.loads(l) for l in salida.splitlines() if l)}


def numeros_con(repo, nombre):
    # La lista de issues trae también los PR. No se usa la búsqueda: su límite
    # (30 por minuto) no da para recorrer la organización.
    salida = gh("api", "--paginate",
                f"repos/{ORG}/{repo}/issues?state=all&per_page=100&labels={url(nombre)}",
                "-q", ".[].number")
    return [int(n) for n in salida.split()]


def url(nombre):
    return urllib.parse.quote(nombre, safe="")


def sincronizar(repo, cat):
    print(f"== {repo}")
    actuales = etiquetas(repo)

    # Si dos antiguas van a la misma nueva, se renombra la más usada y se le
    # juntan las demás, para mover el menor número de issues.
    usos = {v: len(numeros_con(repo, v)) for v in cat["renombrar"] if v in actuales}
    for viejo, nuevo in sorted(cat["renombrar"].items(), key=lambda par: -usos.get(par[0], 0)):
        if viejo not in actuales:
            continue
        if nuevo not in actuales:
            print(f"  renombrar {viejo} -> {nuevo}")
            api("PATCH", f"repos/{ORG}/{repo}/labels/{url(viejo)}", new_name=nuevo)
            actuales[nuevo] = actuales.pop(viejo)
        else:
            nums = numeros_con(repo, viejo)
            print(f"  juntar {viejo} en {nuevo} ({len(nums)} issues/PR)")
            for n in nums:
                api("POST", f"repos/{ORG}/{repo}/issues/{n}/labels", **{"labels[]": nuevo})
            api("DELETE", f"repos/{ORG}/{repo}/labels/{url(viejo)}")
            actuales.pop(viejo)

    deseadas = list(cat["etiquetas"])
    fichero_areas = AQUI / "areas" / f"{repo}.json"
    if fichero_areas.exists():
        deseadas += [dict(a, color=cat["color_area"])
                     for a in json.loads(fichero_areas.read_text(encoding="utf-8"))]
    for n, (_, d) in actuales.items():
        if n.startswith("area:") and not any(e["name"] == n for e in deseadas):
            deseadas.append({"name": n, "color": cat["color_area"], "description": d})

    for e in deseadas:
        n = e["name"]
        if n not in actuales:
            print(f"  crear {n}")
            api("POST", f"repos/{ORG}/{repo}/labels",
                name=n, color=e["color"], description=e["description"])
        elif actuales[n] != (e["color"], e["description"]):
            print(f"  corregir {n}")
            api("PATCH", f"repos/{ORG}/{repo}/labels/{url(n)}",
                color=e["color"], description=e["description"])

    for n in cat["borrar_si_no_se_usan"]:
        if n in actuales:
            if numeros_con(repo, n):
                print(f"  se queda {n}: está en uso")
            else:
                print(f"  borrar {n}")
                api("DELETE", f"repos/{ORG}/{repo}/labels/{url(n)}")


def main():
    cat = json.loads((AQUI / "comunes.json").read_text(encoding="utf-8"))
    pedidos = [a for a in sys.argv[1:] if not a.startswith("--")]
    if pedidos:
        repos = pedidos
    else:
        salida = gh("repo", "list", ORG, "--limit", "500", "--no-archived",
                    "--json", "name,hasIssuesEnabled",
                    "-q", ".[] | select(.hasIssuesEnabled) | .name")
        repos = [r for r in salida.split() if r not in cat["repos_fuera"]]
    for repo in repos:
        sincronizar(repo, cat)


if __name__ == "__main__":
    main()
