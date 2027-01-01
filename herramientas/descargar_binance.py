"""Descarga velas públicas de Binance (spot) y comprueba que estén completas.

Uso: python3 herramientas/descargar_binance.py [--vela 1d|1h] [--desde 2020-01-01] [PARES...]
Solo guarda velas cerradas. No necesita cuenta ni clave.
"""
import argparse, csv, hashlib, io, re, sys, time, urllib.parse, urllib.request, zipfile
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

# Almacén oficial que hay detrás de data.binance.vision
BASE = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
NS = "{http://s3.amazonaws.com/doc/2006-03-01/}"
PASO = {"1d": 86_400_000, "1h": 3_600_000}
DATOS = Path(__file__).resolve().parent.parent / "datos"
CABECERA = ["fecha_utc", "apertura", "maximo", "minimo", "cierre", "volumen"]


def bajar(url):
    for intento in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return r.read()
        except OSError:
            if intento == 3:
                raise
            time.sleep(2 ** intento)


def listar(par, vela, tipo):
    prefijo = f"data/spot/{tipo}/klines/{par}/{vela}/"
    marcador, claves = "", []
    while True:
        q = urllib.parse.urlencode({"prefix": prefijo, "marker": marcador})
        raiz = ET.fromstring(bajar(f"{BASE}?{q}"))
        pagina = [c.findtext(f"{NS}Key") for c in raiz.iter(f"{NS}Contents")]
        claves += [c for c in pagina if c.endswith(".zip")]
        if raiz.findtext(f"{NS}IsTruncated") != "true":
            return claves
        marcador = pagina[-1]


def leer_zip(clave):
    contenido = bajar(f"{BASE}/{clave}")
    firma = bajar(f"{BASE}/{clave}.CHECKSUM").split()[0].decode()
    if hashlib.sha256(contenido).hexdigest() != firma:
        raise ValueError(f"Firma incorrecta: {clave}")
    with zipfile.ZipFile(io.BytesIO(contenido)) as z:
        texto = z.read(z.namelist()[0]).decode()
    filas = []
    for f in csv.reader(io.StringIO(texto)):
        if f and f[0].isdigit():
            ms = int(f[0])
            if ms > 10**14:  # desde 2025 Binance usa microsegundos
                ms //= 1000
            filas.append((ms, *f[1:6]))
    return filas


def descargar(par, vela, desde):
    def periodo(clave):
        return re.search(r"-(\d{4}-\d{2}(?:-\d{2})?)\.zip$", clave).group(1)
    meses = [c for c in listar(par, vela, "monthly") if periodo(c) >= desde[:7]]
    hechos = {periodo(c) for c in meses}
    # Los días sueltos cubren los meses que aún no tienen archivo mensual
    dias = [c for c in listar(par, vela, "daily")
            if periodo(c) >= desde and periodo(c)[:7] not in hechos]
    with ThreadPoolExecutor(10) as pool:
        filas = [f for lote in pool.map(leer_zip, meses + dias) for f in lote]
    inicio = int(datetime.fromisoformat(desde).replace(tzinfo=timezone.utc).timestamp() * 1000)
    return sorted(f for f in filas if f[0] >= inicio)


def fecha(ms, vela):
    d = datetime.fromtimestamp(ms / 1000, timezone.utc)
    return d.strftime("%Y-%m-%d" if vela == "1d" else "%Y-%m-%dT%H:%M")


def revisar(filas, vela):
    """Devuelve (fechas que faltan, repetidas, velas con precios imposibles)."""
    paso, tiempos = PASO[vela], [f[0] for f in filas]
    unicos = set(tiempos)
    faltan = [t for t in range(tiempos[0], tiempos[-1] + 1, paso) if t not in unicos]
    malas = 0
    for t, *valores in filas:
        o, h, l, c, v = map(float, valores)
        malas += not (0 < l <= min(o, c) <= max(o, c) <= h and v >= 0 and t % paso == 0)
    return faltan, len(tiempos) - len(unicos), malas


def main():
    p = argparse.ArgumentParser()
    p.add_argument("pares", nargs="*", default=["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"])
    p.add_argument("--vela", choices=PASO, default="1d")
    p.add_argument("--desde", default="2020-01-01")
    a = p.parse_args()
    DATOS.mkdir(exist_ok=True)
    fallo = False
    print("| Par | Velas | Primera | Última | Faltan | Repetidas | Precios imposibles |")
    print("|---|---|---|---|---|---|---|")
    with ThreadPoolExecutor(4) as pool:  # cuatro pares a la vez
        lotes = list(pool.map(lambda par: descargar(par, a.vela, a.desde), a.pares))
    for par, filas in zip(a.pares, lotes):
        if not filas:
            sys.exit(f"{par}: sin datos")
        destino = DATOS / f"{par}_{a.vela}.csv"
        with open(destino, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(CABECERA)
            w.writerows((fecha(t, a.vela), *v) for t, *v in filas)
        faltan, repetidas, malas = revisar(filas, a.vela)
        fallo |= bool(faltan or repetidas or malas)
        print(f"| {par} | {len(filas)} | {fecha(filas[0][0], a.vela)} | "
              f"{fecha(filas[-1][0], a.vela)} | {len(faltan)} | {repetidas} | {malas} |")
        if faltan:
            print("  Faltan:", ", ".join(fecha(t, a.vela) for t in faltan[:20]), file=sys.stderr)
    sys.exit(1 if fallo else 0)


if __name__ == "__main__":
    main()
