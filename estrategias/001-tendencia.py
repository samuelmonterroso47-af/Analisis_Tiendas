"""Idea 001 - Tendencia: cruce de medias de 50 y 200 días en BTC, ETH, SOL y BNB.

La señal se calcula con la vela cerrada del día D-1 y se opera en la apertura
del día D. Solo usa la biblioteca estándar. No se conecta a ningún sitio.

Versiones:
  A         señal pura, 25% del capital inicial a cada moneda.
  B         misma señal, con stop, tamaño por riesgo y limites.json.
  B-cierre  como B, pero el límite de caída solo se mira al cierre (informativa).
  MANTENER  comprar y aguantar, mismo reparto, fechas y costes que A.
"""
import argparse
import csv
import json
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MONEDAS = ["BTC", "ETH", "SOL", "BNB"]
RAPIDA, LENTA = 50, 200
STOP = 0.20
PARTE_AJUSTE = 0.70


# ---------- datos y señal ----------
def leer_velas(ruta):
    """Devuelve {fecha: (apertura, maximo, minimo, cierre)}; falla si hay huecos."""
    velas, anterior = {}, None
    with open(ruta, newline="") as f:
        for fila in csv.DictReader(f):
            dia = date.fromisoformat(fila["fecha_utc"])
            if anterior and dia != anterior + timedelta(days=1):
                raise SystemExit(f"{ruta}: hueco, repetida o desorden en {dia}")
            a, x, n, c = (float(fila[k]) for k in ("apertura", "maximo", "minimo", "cierre"))
            if not (0 < n <= min(a, c) and max(a, c) <= x):
                raise SystemExit(f"{ruta}: vela incoherente en {dia}")
            velas[dia] = (a, x, n, c)
            anterior = dia
    if not velas:
        raise SystemExit(f"{ruta}: sin datos")
    return velas


def calcular_senal(velas):
    """{fecha: True/False} con cierres hasta esa fecha incluida."""
    dias = list(velas)
    cierres = [velas[d][3] for d in dias]
    senal, dentro = {}, False
    for i in range(LENTA - 1, len(dias)):
        rapida = sum(cierres[i - RAPIDA + 1:i + 1]) / RAPIDA
        lenta = sum(cierres[i - LENTA + 1:i + 1]) / LENTA
        if rapida > lenta:
            dentro = True
        elif rapida < lenta:
            dentro = False
        senal[dias[i]] = dentro
    return senal


# ---------- operaciones ----------
def abrir(moneda, dia, apertura, unidades, com, des, motivo):
    precio = apertura * (1 + des)
    return {"moneda": moneda, "fecha_entrada": dia, "precio_entrada": precio,
            "unidades": unidades, "coste_total": unidades * precio * (1 + com),
            "motivo_entrada": motivo}


def cerrar(op, dia, precio_base, com, des, motivo):
    """Completa la operación y devuelve el efectivo que entra en la cuenta."""
    precio = precio_base * (1 - des)
    ingreso = op["unidades"] * precio * (1 - com)
    op.update(fecha_salida=dia, precio_salida=precio, motivo_salida=motivo,
              ganancia=ingreso - op["coste_total"],
              ganancia_pct=100 * (ingreso / op["coste_total"] - 1))
    return ingreso


def simular_moneda(moneda, velas, senal, dias, capital, com, des, mantener):
    """Versión A (o MANTENER) de una moneda con su propia parte del capital."""
    efectivo, op, ops, curva = capital, None, [], []
    for dia in dias:
        ayer = dia - timedelta(days=1)
        if ayer in senal:  # sin media de 200 no se opera (tampoco MANTENER)
            apertura = velas[dia][0]
            quiere = True if mantener else senal[ayer]
            if op and not quiere:
                efectivo += cerrar(op, dia, apertura, com, des, "media 50 bajo 200")
                op = None
            elif not op and quiere:
                unidades = efectivo / (apertura * (1 + des) * (1 + com))
                motivo = "comprar y aguantar" if mantener else "media 50 sobre 200"
                op = abrir(moneda, dia, apertura, unidades, com, des, motivo)
                efectivo = 0.0
                ops.append(op)
        if op and dia == dias[-1]:
            efectivo += cerrar(op, dia, velas[dia][3], com, des, "fin de tramo")
            op = None
        curva.append(efectivo + (op["unidades"] * velas[dia][3] if op else 0.0))
    return ops, curva


def simular_limites(velas, senal, dias, capital, com, des, lim, solo_cierre=False):
    """Versión B: una sola cuenta para las cuatro monedas.

    El límite de caída se vigila durante el día, como el stop: se supone que los
    mínimos de todas las monedas coinciden y se vende al tocar el límite.
    Con solo_cierre=True se mira solo al cierre y se vende en la apertura siguiente.
    """
    riesgo = lim["riesgo_maximo_por_operacion_pct"] / 100
    max_dia = lim["perdida_maxima_diaria_pct"] / 100
    max_caida = lim["caida_maxima_desde_maximo_pct"] / 100
    efectivo = maximo = cierre_ayer = capital
    abiertas, espera_cruce, ops, avisos = {}, set(), [], []
    curva, expuesto = [], []
    realizado = dict.fromkeys(MONEDAS, 0.0)
    curvas = {m: [] for m in MONEDAS}
    peor_dia = peor_caida = 0.0
    cerrar_todo = parado = False

    def valor(dia, campo):
        return efectivo + sum(o["unidades"] * velas[m][dia][campo] for m, o in abiertas.items())

    def salir(m, dia, precio, motivo):
        nonlocal efectivo
        op = abiertas.pop(m)
        efectivo += cerrar(op, dia, precio, com, des, motivo)
        realizado[m] += op["ganancia"]

    for dia in dias:
        ayer = dia - timedelta(days=1)
        # 1) Apertura: límites con lo que se sabe en ese momento
        en_apertura = valor(dia, 0)
        bloqueo_diario = en_apertura <= cierre_ayer * (1 - max_dia)
        hueco = not solo_cierre and en_apertura <= maximo * (1 - max_caida)
        if not parado and (cerrar_todo or hueco):
            for m in list(abiertas):
                salir(m, dia, velas[m][dia][0], "límite de caída")
            parado = True
            avisos.append((dia, "caída máxima: todo cerrado hasta el fin del tramo"))
        # 2) Apertura: salidas (señal o hueco bajo el stop)
        for m in list(abiertas):
            apertura = velas[m][dia][0]
            if not senal[m][ayer]:
                salir(m, dia, apertura, "media 50 bajo 200")
            elif apertura <= abiertas[m]["stop"]:
                salir(m, dia, apertura, "stop en apertura")
                espera_cruce.add(m)
        # 3) Apertura: entradas
        cuenta = valor(dia, 0)
        for m in MONEDAS:
            if not senal[m].get(ayer, False):
                espera_cruce.discard(m)
                continue
            if m in abiertas or m in espera_cruce or parado or bloqueo_diario:
                continue
            entrada = velas[m][dia][0] * (1 + des)
            stop = entrada * (1 - STOP)
            perdida_unidad = entrada * (1 + com) - stop * (1 - des) * (1 - com)
            unidades = min(cuenta * riesgo / perdida_unidad,
                           max(efectivo, 0) / (entrada * (1 + com)))
            op = abrir(m, dia, velas[m][dia][0], unidades, com, des, "media 50 sobre 200")
            op.update(stop=stop, cuenta_entrada=cuenta)
            efectivo -= op["coste_total"]
            abiertas[m] = op
            ops.append(op)
        # 4) Durante el día: stops con el mínimo
        for m in list(abiertas):
            if velas[m][dia][2] <= abiertas[m]["stop"]:
                salir(m, dia, abiertas[m]["stop"], "stop")
                espera_cruce.add(m)
        # 5) Límite de caída durante el día, con todos los mínimos a la vez
        limite, bajo = maximo * (1 - max_caida), valor(dia, 2)
        if not solo_cierre and not parado and bajo <= limite:
            arriba = valor(dia, 0)
            # parte del camino apertura-mínimo en la que la cuenta toca el límite
            parte = (arriba - limite) / (arriba - bajo) if arriba > limite else 1.0
            for m in list(abiertas):
                apertura, _, minimo, _ = velas[m][dia]
                salir(m, dia, apertura + parte * (minimo - apertura), "límite de caída")
            parado = True
            avisos.append((dia, "caída máxima: todo cerrado hasta el fin del tramo"))
        peor = min(en_apertura, valor(dia, 2))
        peor_dia = min(peor_dia, peor / cierre_ayer - 1)
        peor_caida = min(peor_caida, peor / maximo - 1)
        if peor <= cierre_ayer * (1 - max_dia):
            avisos.append((dia, "pérdida diaria: sin entradas nuevas hasta mañana"))
        # 6) Cierre
        expuesto.append(1 - efectivo / valor(dia, 3))
        if dia == dias[-1]:
            for m in list(abiertas):
                salir(m, dia, velas[m][dia][3], "fin de tramo")
        cierre_ayer = valor(dia, 3)
        cerrar_todo = solo_cierre and not parado and cierre_ayer <= maximo * (1 - max_caida)
        maximo = max(maximo, cierre_ayer)
        curva.append(cierre_ayer)
        for m in MONEDAS:
            latente = (abiertas[m]["unidades"] * velas[m][dia][3] - abiertas[m]["coste_total"]
                       if m in abiertas else 0.0)
            curvas[m].append(capital + realizado[m] + latente)
    extra = {"avisos": avisos, "peor_dia": 100 * peor_dia, "peor_caida": 100 * peor_caida,
             "exposicion": 100 * sum(expuesto) / len(expuesto)}
    return ops, curva, curvas, extra


# ---------- medidas ----------
def medir(ops, curva, capital):
    maximo, caida = capital, 0.0
    for v in curva:
        maximo = max(maximo, v)
        caida = min(caida, v / maximo - 1)
    return {"ganancia": curva[-1] - capital, "ganancia_pct": 100 * (curva[-1] / capital - 1),
            "caida_pct": 100 * caida, "ops": len(ops),
            "aciertos": sum(o["ganancia"] > 0 for o in ops),
            "fin": sum(o["motivo_salida"] == "fin de tramo" for o in ops)}


def probar_tramo(velas, senal, dias, capital, com, des, lim):
    res, todas = {}, []
    parte = capital / len(MONEDAS)
    for version in ("A", "MANTENER"):
        ops_v, curvas = [], []
        for m in MONEDAS:
            ops, curva = simular_moneda(m, velas[m], senal[m], dias, parte, com, des,
                                        version == "MANTENER")
            res[version, m] = medir(ops, curva, parte)
            ops_v += ops
            curvas.append(curva)
        res[version, "CONJUNTO"] = medir(ops_v, [sum(v) for v in zip(*curvas)], capital)
        todas += [dict(o, version=version) for o in ops_v]
    ops, curva, curvas, extra = simular_limites(velas, senal, dias, capital, com, des, lim)
    res["B", "CONJUNTO"] = medir(ops, curva, capital)
    for m in MONEDAS:
        res["B", m] = medir([o for o in ops if o["moneda"] == m], curvas[m], capital)
    todas += [dict(o, version="B") for o in ops]
    ops, curva, _, _ = simular_limites(velas, senal, dias, capital, com, des, lim, True)
    res["B-cierre", "CONJUNTO"] = medir(ops, curva, capital)
    todas += [dict(o, version="B-cierre") for o in ops]
    return res, todas, extra


def mostrar(nombre, dias, res, extra, ops):
    print(f"\n### {nombre}: {dias[0]} a {dias[-1]} ({len(dias)} días)\n")
    print("| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima "
          "| Operaciones | Aciertos | Cerradas por fin de tramo |")
    print("|---|---|---:|---:|---:|---:|---:|---:|")
    for v in ("A", "B", "MANTENER", "B-cierre"):
        for m in ["CONJUNTO"] + (MONEDAS if v != "B-cierre" else []):
            r = res[v, m]
            ac = f"{r['aciertos']}/{r['ops']} ({100 * r['aciertos'] / r['ops']:.1f}%)" if r["ops"] else "-"
            print(f"| {v} | {m} | {r['ganancia']:.2f} | {r['ganancia_pct']:.2f}% "
                  f"| {r['caida_pct']:.2f}% | {r['ops']} | {ac} | {r['fin']} |")
    print(f"\nB: dinero invertido de media {extra['exposicion']:.2f}% de la cuenta; "
          f"peor día {extra['peor_dia']:.2f}%; peor caída desde máximo {extra['peor_caida']:.2f}% "
          "(peor caso, con los mínimos del día).")
    print("Saltos de límites de cuenta en B:", "ninguno" if not extra["avisos"] else "")
    for dia, texto in extra["avisos"]:
        print(f"- {dia}: {texto}")
    stops = [o for o in ops if o["version"] == "B" and o["motivo_salida"].startswith("stop")]
    print("Stops en B:", "ninguno" if not stops else "")
    for o in sorted(stops, key=lambda o: o["fecha_salida"]):
        print(f"- {o['fecha_salida']} {o['moneda']}: {o['motivo_salida']}, {o['ganancia']:.2f} USDT "
              f"({100 * o['ganancia'] / o['cuenta_entrada']:.2f}% de la cuenta al entrar)")


def guardar_csv(ruta, filas):
    campos = ["tramo", "version", "moneda", "fecha_entrada", "precio_entrada", "unidades", "stop",
              "cuenta_entrada", "motivo_entrada", "fecha_salida", "precio_salida", "motivo_salida",
              "coste_total", "ganancia", "ganancia_pct"]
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
    fines = {max(v) for v in velas.values()}
    if len(fines) != 1:
        raise SystemExit(f"Las monedas no acaban el mismo día: {fines}")
    senal = {m: calcular_senal(v) for m, v in velas.items()}
    inicio, fin = min(min(v) for v in velas.values()), fines.pop()
    calendario = [inicio + timedelta(days=i) for i in range((fin - inicio).days + 1)]
    n = int(len(calendario) * PARTE_AJUSTE)
    primero = min(min(s) for s in senal.values()) + timedelta(days=1)
    tramos = {"ajuste": [d for d in calendario[:n] if d >= primero], "examen": calendario[n:]}
    print(f"Datos: {inicio} a {fin}. Corte: el examen empieza el {calendario[n]}.")
    print(f"Comisión {100 * a.comision:.3f}% y deslizamiento {100 * a.deslizamiento:.3f}% por lado. "
          f"Capital {a.capital:.0f} USDT por tramo.")
    for m in MONEDAS:
        print(f"{m}: {len(velas[m])} velas desde {min(velas[m])}; operable desde "
              f"{min(senal[m]) + timedelta(days=1)}")
    filas = []
    for nombre, dias in tramos.items():
        if a.tramo in (nombre, "ambos"):
            res, ops, extra = probar_tramo(velas, senal, dias, a.capital, a.comision,
                                           a.deslizamiento, lim)
            mostrar(nombre.upper(), dias, res, extra, ops)
            filas += [dict(o, tramo=nombre) for o in ops]
    if a.csv:
        guardar_csv(a.csv, filas)


if __name__ == "__main__":
    main()
