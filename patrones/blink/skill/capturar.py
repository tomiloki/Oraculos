"""Capturador de Blink.

Saca las capturas de un sitio en los dos anchos canonicos y arma el visor.

Se usa en dos fases, porque el cambio de codigo ocurre entre una y otra:

    python capturar.py antes      # antes de tocar nada
    ... se hace el cambio ...
    python capturar.py despues    # captura y arma blink.html

Las capturas intermedias quedan en .blink/ y se pueden cerrar la terminal
entre las dos fases sin perder nada.

Las imagenes nunca pasan por el contexto del agente: se escriben a disco y
se embeben. Ese es el punto.

Requisitos: playwright (con chromium instalado) y Pillow.
"""

import argparse
import base64
import io
import json
import pathlib
import shutil
import sys
import time

from PIL import Image
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent
PLANTILLA = AQUI / "plantilla.html"

# Anchos canonicos de Blink. No se eligen por corrida: comparar un antes de
# 1440 con un despues de 1280 invalida el parpadeo.
VIEWPORTS = {"d": 1440, "m": 390}

CALIDAD_WEBP = 72
ALTO_VENTANA = 900
ESPERA_MAXIMA_MS = 20000


def cargar_config(ruta):
    if not ruta.exists():
        sys.exit(
            f"No existe {ruta}.\n\n"
            "Crea un archivo asi:\n\n"
            "{\n"
            '  "base": "http://localhost:5173",\n'
            '  "pantallas": [\n'
            '    { "id": "catalogo", "t": "Catalogo", "ruta": "/catalogo" },\n'
            '    { "id": "producto", "t": "Ficha de producto", "ruta": "/producto/18",\n'
            '      "espera": ".product-detail" }\n'
            "  ]\n"
            "}\n\n"
            'El "id" es el identificador estable de la pantalla, sin el sufijo de\n'
            'viewport: Blink le agrega "-d" y "-m". "espera" es opcional: un\n'
            "selector CSS que tiene que aparecer antes de capturar."
        )
    cfg = json.loads(ruta.read_text(encoding="utf-8"))
    if not cfg.get("base") or not cfg.get("pantallas"):
        sys.exit(f'{ruta} tiene que definir "base" y "pantallas".')
    for p in cfg["pantallas"]:
        for clave in ("id", "t", "ruta"):
            if clave not in p:
                sys.exit(f'Falta "{clave}" en una pantalla de {ruta}: {p}')
        if "-" in p["id"]:
            sys.exit(
                f'El id "{p["id"]}" no puede tener guiones: Blink usa el ultimo '
                "guion para separar el viewport."
            )
    return cfg


def capturar(cfg, destino):
    """Captura todas las pantallas en los dos anchos y las guarda como PNG."""
    destino.mkdir(parents=True, exist_ok=True)
    base = cfg["base"].rstrip("/")
    hechas = 0

    with sync_playwright() as p:
        navegador = p.chromium.launch()
        for pantalla in cfg["pantallas"]:
            url = base + "/" + pantalla["ruta"].lstrip("/")
            for vp, ancho in VIEWPORTS.items():
                pagina = navegador.new_page(
                    viewport={"width": ancho, "height": ALTO_VENTANA}
                )
                try:
                    pagina.goto(url, wait_until="networkidle", timeout=ESPERA_MAXIMA_MS)
                    if pantalla.get("espera"):
                        pagina.wait_for_selector(
                            pantalla["espera"], timeout=ESPERA_MAXIMA_MS
                        )
                    # Sin esto el antes puede salir con la fuente de respaldo y
                    # el despues con la real: se moveria todo y el parpadeo
                    # mostraria un cambio que no existe.
                    pagina.evaluate("document.fonts.ready")
                    png = pagina.screenshot(full_page=True)
                except Exception as e:
                    pagina.close()
                    navegador.close()
                    sys.exit(f'Fallo al capturar {pantalla["id"]}-{vp} en {url}\n  {e}')

                (destino / f'{pantalla["id"]}-{vp}.png').write_bytes(png)
                print(f'  {pantalla["id"]}-{vp}')
                hechas += 1
                pagina.close()
        navegador.close()
    return hechas


def a_webp_base64(ruta_png):
    """Playwright solo escribe PNG y JPEG. El visor embebe WebP."""
    im = Image.open(ruta_png).convert("RGB")
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=CALIDAD_WEBP, method=6)
    return base64.b64encode(buf.getvalue()).decode()


def armar(cfg, dir_antes, dir_despues, salida):
    entradas = []
    faltantes = []
    for pantalla in cfg["pantallas"]:
        for vp, ancho in VIEWPORTS.items():
            ident = f'{pantalla["id"]}-{vp}'
            a, d = dir_antes / f"{ident}.png", dir_despues / f"{ident}.png"
            if not a.exists() or not d.exists():
                faltantes.append(ident)
                continue
            entradas.append(
                {
                    "id": ident,
                    "t": pantalla["t"],
                    "w": ancho,
                    "ant": a_webp_base64(a),
                    "des": a_webp_base64(d),
                }
            )

    if faltantes:
        print(f"  sin par completo, quedan fuera: {', '.join(faltantes)}")
    if not entradas:
        sys.exit("No hay ningun par completo. Falta correr la fase 'antes'.")

    plantilla = PLANTILLA.read_text(encoding="utf-8")
    if "/*BLINK:DATOS*/" not in plantilla:
        sys.exit(f"{PLANTILLA} no tiene el marcador /*BLINK:DATOS*/")
    datos = ",".join(json.dumps(e, ensure_ascii=False) for e in entradas)
    salida.write_text(plantilla.replace("/*BLINK:DATOS*/", datos), encoding="utf-8")
    return entradas, faltantes


def main():
    ap = argparse.ArgumentParser(description="Capturador de Blink.")
    ap.add_argument("fase", choices=["antes", "despues", "limpiar"])
    ap.add_argument("--config", default="blink.json", help="por defecto blink.json")
    ap.add_argument("--salida", default="blink.html", help="por defecto blink.html")
    ap.add_argument("--trabajo", default=".blink", help="por defecto .blink")
    args = ap.parse_args()

    trabajo = pathlib.Path(args.trabajo)

    if args.fase == "limpiar":
        if trabajo.exists():
            shutil.rmtree(trabajo)
            print(f"Borrado {trabajo}")
        else:
            print(f"No hay nada en {trabajo}")
        return

    cfg = cargar_config(pathlib.Path(args.config))
    inicio = time.time()

    if args.fase == "antes":
        destino = trabajo / "antes"
        if destino.exists():
            shutil.rmtree(destino)
        n = capturar(cfg, destino)
        print(
            f"\n{n} capturas del ANTES en {destino}\n"
            "Hacer el cambio y luego ejecutar:  python capturar.py despues"
        )
        return

    # fase despues
    dir_antes = trabajo / "antes"
    if not dir_antes.exists():
        sys.exit(
            f"No hay capturas del antes en {dir_antes}.\n"
            "Ejecutar primero:  python capturar.py antes"
        )
    destino = trabajo / "despues"
    if destino.exists():
        shutil.rmtree(destino)
    capturar(cfg, destino)

    salida = pathlib.Path(args.salida)
    entradas, faltantes = armar(cfg, dir_antes, destino, salida)
    kb = salida.stat().st_size / 1024
    print(
        f"\n{salida}\n"
        f"  {len(entradas)} pares | {kb:.0f} KB | {time.time() - inicio:.1f} s"
    )
    print("  ids: " + ", ".join(e["id"] for e in entradas))


if __name__ == "__main__":
    main()
