"""Idea 005 - Cambio de mes: compra las cuatro monedas el último día de cada mes.

Entrada: apertura del último día natural del mes (UTC).
Salida:  apertura del día 4 del mes siguiente.
La señal es solo el calendario; no usa ningún precio. Parámetros fijos, sin
optimizar. Solo usa la biblioteca estándar. No se conecta a ningún sitio.

Versiones:
  A         señal pura, 25% del capital de ese momento a cada moneda.
  B         misma señal, con stop, tamaño por riesgo y limites.json.
  MANTENER  comprar y aguantar las cuatro durante todo el tramo.
"""
import argparse
import csv
import json
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MONEDAS = ["BTC", "ETH", "SOL", "BNB"]
DIA_SALIDA = 4
STOP = 0.10
RIESGO_CONJUNTO_PCT = 1.0  # se reparte entre las cuatro: 0,25% cada una
UN_DIA = timedelta(days=1)
INICIO_EXAMEN, FIN_EXAMEN = date(2024, 11, 24), date(2026, 12, 31)


# ---------- datos y señal ----------
def leer_velas(ruta):
    """{fecha: (apertura, maximo, minimo, cierre)} hasta FIN_EXAMEN; falla si hay huecos."""
    velas, anterior = {}, None
    with open(ruta, newline="") as f:
        for fila in csv.DictReader(f):
            dia = date.fromisoformat(fila["fecha_utc"])
            if dia > FIN_EXAMEN:
                break
            if anterior and dia != anterior + UN_DIA:
                raise SystemExit(f"{ruta}: hueco, repetida o desorden en {dia}")
            a, x, n, c = (float(fila[k]) for k in ("apertura", "maximo", "minimo", "cierre"))
            if not (0 < n <= min(a, c) and max(a, c) <= x):
                raise SystemExit(f"{ruta}: vela incoherente en {dia}")
            velas[dia] = (a, x, n, c)
            anterior = dia
    if anterior != FIN_EXAMEN:
        raise SystemExit(f"{ruta}: los datos acaban en {anterior}, no en {FIN_EXAMEN}")
    return velas


def calcular_ventanas(dias):
    """{entrada: salida} de los cambios de mes que caben enteros en el tramo."""
    ventanas = {}
    for dia in dias:
        manana = dia + UN_DIA
        salida = manana.replace(day=DIA_SALIDA)
        if manana.day == 1 and salida <= dias[-1]:
            ventanas[dia] = salida
    return ventanas


# ---------- operaciones ----------
def abrir(moneda, dia, apertura, unidades, com, des, motivo):
    precio = apertura * (1 + des)
    return {"moneda": moneda, "fecha_entrada": dia, "precio_entrada": precio,
            "unidades": unidades, "coste_total": unidades * precio * (1 + com),
            "comisiones": unidades * precio * com, "deslizamiento": unidades * apertura * des,
            "motivo_entrada": motivo}


def cerrar(op, dia, precio_base, com, des, motivo):
    """Completa la operación y devuelve el efectivo que entra en la cuenta."""
    precio = precio_base * (1 - des)
    ingreso = op["unidades"] * precio * (1 - com)
    op["comisiones"] += op["unidades"] * precio * com
    op["deslizamiento"] += op["unidades"] * precio_base * des
    op.update(fecha_salida=dia, precio_salida=precio, motivo_salida=motivo,
              ganancia=ingreso - op["coste_total"],
              ganancia_pct=100 * (ingreso / op["coste_total"] - 1))
    return ingreso


def simular(velas, dias, ventanas, capital, com, des, lim=None):
    """Una cuenta para las cuatro monedas. Sin lim es la versión A; con lim, la B.

    ventanas es {entrada: salida}; vale cualquier lista que no se solape.
    Límite diario: impide comprar hasta mañana, no vende lo abierto.
    Límite de caída: vende todo al tocarlo y no opera más en el tramo. Durante
    el día se supone que los mínimos de todas las monedas coinciden.
    """
    con_limites = lim is not None
    if con_limites:
        conjunto = min(RIESGO_CONJUNTO_PCT, lim["riesgo_maximo_por_operacion_pct"])
        riesgo = conjunto / 100 / len(MONEDAS)
        max_dia = lim["perdida_maxima_diaria_pct"] / 100
        max_caida = lim["caida_maxima_desde_maximo_pct"] / 100
    efectivo = maximo = cierre_ayer = capital
    abiertas, ops, avisos, curva, invertido = {}, [], [], [], []
    realizado = dict.fromkeys(MONEDAS, 0.0)
    curvas = {m: [] for m in MONEDAS}
    peor_dia = peor_caida = 0.0
    salida, parado = None, False

    def valor(dia, campo):
        return efectivo + sum(o["unidades"] * velas[m][dia][campo] for m, o in abiertas.items())

    def vender(m, dia, precio, motivo):
        nonlocal efectivo
        op = abiertas.pop(m)
        efectivo += cerrar(op, dia, precio, com, des, motivo)
        realizado[m] += op["ganancia"]

    def parar(dia):
        nonlocal parado
        parado = True
        avisos.append((dia, "caída máxima: todo cerrado hasta el fin del tramo"))

    for dia in dias:
        # 1) Apertura: límites con lo que se sabe en ese momento
        en_apertura = valor(dia, 0)
        bloqueo_diario = con_limites and en_apertura <= cierre_ayer * (1 - max_dia)
        if con_limites and not parado and en_apertura <= maximo * (1 - max_caida):
            for m in list(abiertas):
                vender(m, dia, velas[m][dia][0], "límite de caída")
            parar(dia)
        # 2) Apertura: salidas (día 4, o hueco bajo el stop)
        for m in list(abiertas):
            apertura = velas[m][dia][0]
            if dia == salida:
                vender(m, dia, apertura, "apertura del día 4")
            elif con_limites and apertura <= abiertas[m]["stop"]:
                vender(m, dia, apertura, "stop en apertura")
        # 3) Apertura: entradas, todas con la cuenta de antes de comprar
        if dia in ventanas and not parado and not bloqueo_diario:
            salida, cuenta = ventanas[dia], valor(dia, 0)
            for m in MONEDAS:
                if dia not in velas[m]:
                    continue  # su parte se queda en USDT
                base = velas[m][dia][0]
                entrada = base * (1 + des)
                unidades = cuenta / len(MONEDAS) / (entrada * (1 + com))
                stop = ""
                if con_limites:
                    stop = entrada * (1 - STOP)
                    perdida_unidad = entrada * (1 + com) - stop * (1 - des) * (1 - com)
                    unidades = min(unidades, cuenta * riesgo / perdida_unidad)
                op = abrir(m, dia, base, unidades, com, des, "último día del mes")
                op.update(stop=stop, cuenta_entrada=cuenta)
                efectivo -= op["coste_total"]
                abiertas[m] = op
                ops.append(op)
        # 4) Durante el día: stops y después límite de caída, con los mínimos
        if con_limites:
            for m in list(abiertas):
                if velas[m][dia][2] <= abiertas[m]["stop"]:
                    vender(m, dia, abiertas[m]["stop"], "stop")
            limite, arriba, bajo = maximo * (1 - max_caida), valor(dia, 0), valor(dia, 2)
            if not parado and bajo <= limite:
                # parte del camino apertura-mínimo en la que la cuenta toca el límite
                parte = (arriba - limite) / (arriba - bajo) if arriba > limite else 0.0
                for m in list(abiertas):
                    apertura, _, minimo, _ = velas[m][dia]
                    vender(m, dia, apertura + parte * (minimo - apertura), "límite de caída")
                parar(dia)
        peor = min(en_apertura, valor(dia, 2))
        peor_dia = min(peor_dia, peor / cierre_ayer - 1)
        peor_caida = min(peor_caida, peor / maximo - 1)
        if con_limites and peor <= cierre_ayer * (1 - max_dia):
            avisos.append((dia, "pérdida diaria: sin compras nuevas hasta mañana"))
        # 5) Cierre
        cierre_ayer = valor(dia, 3)
        invertido.append(1 - efectivo / cierre_ayer)
        maximo = max(maximo, cierre_ayer)
        curva.append(cierre_ayer)
        for m in MONEDAS:
            latente = (abiertas[m]["unidades"] * velas[m][dia][3] - abiertas[m]["coste_total"]
                       if m in abiertas else 0.0)
            curvas[m].append(capital + realizado[m] + latente)
    if abiertas:
        raise SystemExit("Error: quedan posiciones abiertas al acabar el tramo")
    extra = {"avisos": avisos, "peor_dia": 100 * peor_dia, "peor_caida": 100 * peor_caida,
             "invertido": 100 * sum(invertido) / len(invertido)}
    return ops, curva, curvas, extra


def mantener(velas, dias, capital, com, des):
    """25% del capital inicial a cada moneda desde su primera vela del tramo."""
    parte, ops, curvas = capital / len(MONEDAS), [], {}
    for m in MONEDAS:
        op, curva = None, []
        for dia in dias:
            if op is None and dia in velas[m]:
                base = velas[m][dia][0]
                unidades = parte / (base * (1 + des) * (1 + com))
                op = abrir(m, dia, base, unidades, com, des, "comprar y aguantar")
                op.update(stop="", cuenta_entrada=parte)
            curva.append(op["unidades"] * velas[m][dia][3] if op else parte)
        curva[-1] = cerrar(op, dias[-1], velas[m][dias[-1]][3], com, des, "fin de tramo")
        ops.append(op)
        curvas[m] = curva
    return ops, [sum(v) for v in zip(*curvas.values())], curvas, {}


# ---------- medidas ----------
def caida_maxima(curva, inicio):
    maximo, caida = inicio, 0.0
    for v in curva:
        maximo = max(maximo, v)
        caida = min(caida, v / maximo - 1)
    return 100 * caida


def por_mes(ops):
    """{fecha de entrada: ganancia de la cesta}; el mes es la unidad de recuento."""
    meses = {}
    for o in ops:
        meses[o["fecha_entrada"]] = meses.get(o["fecha_entrada"], 0.0) + o["ganancia"]
    return meses


def tasa(valores):
    n, ac = len(valores), sum(v > 0 for v in valores)
    return f"{ac}/{n} ({100 * ac / n:.1f}%)" if n else "-"


def probar(nombre, velas, dias, capital, com, des, lim):
    ventanas = calcular_ventanas(dias)

    def todas(c, d):
        return {"A": simular(velas, dias, ventanas, capital, c, d),
                "B": simular(velas, dias, ventanas, capital, c, d, lim),
                "MANTENER": mantener(velas, dias, capital, c, d)}
    res, gratis = todas(com, des), todas(0.0, 0.0)

    print(f"\n### {nombre.upper()}: {dias[0]} a {dias[-1]} ({len(dias)} días)\n")
    print(f"Ventanas: {len(ventanas)}; primera entrada {min(ventanas)}, "
          f"última salida {max(ventanas.values())}.\n")
    print("| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima | Meses "
          "| Meses con ganancia | Compras | Compras con ganancia | Media neta por compra |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for v, (ops, curva, curvas, _) in res.items():
        for m in ["CONJUNTO"] + MONEDAS:
            de_m = [o for o in ops if m in ("CONJUNTO", o["moneda"])]
            c = curva if m == "CONJUNTO" else curvas[m]
            base = capital / len(MONEDAS) if v == "MANTENER" and m != "CONJUNTO" else capital
            meses = por_mes(de_m).values()
            n_meses, t_meses = ("-", "-") if v == "MANTENER" else (len(meses), tasa(meses))
            media = sum(o["ganancia_pct"] for o in de_m) / len(de_m) if de_m else 0.0
            print(f"| {v} | {m} | {c[-1] - base:.2f} | {100 * (c[-1] / base - 1):.2f}% "
                  f"| {caida_maxima(c, base):.2f}% | {n_meses} | {t_meses} | {len(de_m)} "
                  f"| {tasa([o['ganancia'] for o in de_m])} | {media:.3f}% |")

    print("\n| Versión | Comisiones (USDT) | Deslizamiento (USDT) | Total costes "
          "| Ganancia neta | Ganancia si costaran cero | Diferencia |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for v, (ops, curva, _, _) in res.items():
        c, d = sum(o["comisiones"] for o in ops), sum(o["deslizamiento"] for o in ops)
        neta, bruta = curva[-1] - capital, gratis[v][1][-1] - capital
        print(f"| {v} | {c:.2f} | {d:.2f} | {c + d:.2f} | {neta:.2f} | {bruta:.2f} "
              f"| {bruta - neta:.2f} |")
    print()
    for v in ("A", "B"):
        ops, curva, _, e = res[v]
        meses = sorted(por_mes(ops).items(), key=lambda x: x[1])
        print(f"- {v}: dinero invertido de media {e['invertido']:.2f}% de la cuenta; peor día "
              f"{e['peor_dia']:.2f}% y peor caída {e['peor_caida']:.2f}% con los mínimos del día.")
        for texto, lista in (("mejores", meses[::-1][:3]), ("peores", meses[:3])):
            print(f"  - Tres {texto} meses (por entrada): "
                  + "; ".join(f"{d} {g:+.2f}" for d, g in lista)
                  + f". Suman {sum(g for _, g in lista):+.2f} USDT.")
        print(f"  - Ganancia sin los tres mejores (resta simple): "
              f"{curva[-1] - capital - sum(g for _, g in meses[::-1][:3]):.2f} USDT.")
    avisos = res["B"][3]["avisos"]
    print("\nLímites de cuenta en B:", "no saltó ninguno" if not avisos else "")
    for dia, texto in avisos:
        print(f"- {dia}: {texto}")
    stops = sorted((o for o in res["B"][0] if o["motivo_salida"].startswith("stop")),
                   key=lambda o: o["fecha_salida"])
    print(f"\nStops en B: {len(stops)}, en {len(por_mes(stops))} meses; "
          f"suman {sum(o['ganancia'] for o in stops):.2f} USDT")
    for o in stops:
        print(f"- {o['fecha_salida']} {o['moneda']}: {o['motivo_salida']}, {o['ganancia']:.2f} USDT "
              f"({100 * o['ganancia'] / o['cuenta_entrada']:.2f}% de la cuenta al entrar)")
    return [dict(o, tramo=nombre, version=v) for v, r in res.items() for o in r[0]]


def guardar_csv(ruta, filas):
    campos = ["tramo", "version", "moneda", "fecha_entrada", "precio_entrada", "unidades", "stop",
              "cuenta_entrada", "motivo_entrada", "fecha_salida", "precio_salida", "motivo_salida",
              "coste_total", "comisiones", "deslizamiento", "ganancia", "ganancia_pct"]
    with open(ruta, "w", newline="") as f:
        w = csv.DictWriter(f, campos, restval="")
        w.writeheader()
        for o in filas:
            w.writerow({k: f"{v:.8f}" if isinstance(v, float) else v for k, v in o.items()})


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    p.add_argument("--datos", default=str(RAIZ / "datos"), help="carpeta con los CSV")
    p.add_argument("--limites", default=str(RAIZ / "limites.json"))
    p.add_argument("--comision", type=float, default=0.001, help="por lado; 0.001 = 0,10%%")
    p.add_argument("--deslizamiento", type=float, default=0.0005, help="por lado; 0.0005 = 0,05%%")
    p.add_argument("--capital", type=float, default=10000.0)
    p.add_argument("--tramo", choices=["ajuste", "examen", "ambos"], default="ajuste")
    p.add_argument("--csv", help="guarda aquí la lista de operaciones")
    a = p.parse_args()

    lim = json.loads(Path(a.limites).read_text())
    velas = {m: leer_velas(Path(a.datos) / f"{m}USDT_1d.csv") for m in MONEDAS}
    inicio = min(min(v) for v in velas.values())
    calendario = [inicio + timedelta(days=i) for i in range((FIN_EXAMEN - inicio).days + 1)]
    tramos = {"ajuste": [d for d in calendario if d < INICIO_EXAMEN],
              "examen": [d for d in calendario if d >= INICIO_EXAMEN]}
    print(f"Datos: {inicio} a {FIN_EXAMEN}. Corte: el examen empieza el {INICIO_EXAMEN}.")
    print(f"Comisión {100 * a.comision:.3f}% y deslizamiento {100 * a.deslizamiento:.3f}% por lado. "
          f"Capital {a.capital:.0f} USDT por tramo.")
    for m in MONEDAS:
        print(f"{m}: {len(velas[m])} velas desde {min(velas[m])}")
    filas = []
    for nombre, dias in tramos.items():
        if a.tramo in (nombre, "ambos"):
            filas += probar(nombre, velas, dias, a.capital, a.comision, a.deslizamiento, lim)
    if a.csv:
        guardar_csv(a.csv, filas)


if __name__ == "__main__":
    main()
