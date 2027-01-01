"""Idea 002 - Ruptura: canal de 55 y 20 días en BTC, ETH, SOL y BNB (velas de 1 día).

Entrada: cierre de D-1 por encima del máximo de los 55 días anteriores a D-1.
Salida:  cierre de D-1 por debajo del mínimo de los 20 días anteriores a D-1.
Siempre se opera en la apertura de D. Solo biblioteca estándar, sin conexiones.

Versiones:
  A         señal pura, 25% del capital inicial a cada moneda.
  B         misma señal, con stop, tamaño por riesgo y limites.json.
  MANTENER  comprar y aguantar, mismo reparto, fechas y costes que A.
"""
import argparse
import csv
import json
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MONEDAS = ["BTC", "ETH", "SOL", "BNB"]
DIAS_ENTRADA, DIAS_SALIDA = 55, 20
STOP = 0.20
PARTE_AJUSTE = 0.70
UN_DIA = timedelta(days=1)
A, X, N, C = range(4)  # apertura, máximo, mínimo, cierre


# ---------- datos y señal ----------
def leer_velas(ruta):
    """{fecha: (apertura, máximo, mínimo, cierre)}. Para si hay huecos o velas raras."""
    velas, anterior = {}, None
    with open(ruta, newline="") as f:
        for fila in csv.DictReader(f):
            dia = date.fromisoformat(fila["fecha_utc"])
            v = tuple(float(fila[k]) for k in ("apertura", "maximo", "minimo", "cierre"))
            if anterior and dia != anterior + UN_DIA:
                raise SystemExit(f"{ruta}: hueco, repetida o desorden en {dia}")
            if not 0 < v[N] <= min(v[A], v[C]) <= max(v[A], v[C]) <= v[X]:
                raise SystemExit(f"{ruta}: vela incoherente en {dia}")
            velas[dia] = v
            anterior = dia
    if not velas:
        raise SystemExit(f"{ruta}: sin datos")
    return velas


def calcular_senales(velas):
    """{fecha: 'compra' | 'venta' | ''} al cierre de esa fecha.

    Los rangos [i-55, i) y [i-20, i) excluyen la vela i, que es la que rompe.
    """
    dias, v = list(velas), list(velas.values())
    senales = {}
    for i in range(DIAS_ENTRADA, len(v)):
        techo = max(x[X] for x in v[i - DIAS_ENTRADA:i])
        suelo = min(x[N] for x in v[i - DIAS_SALIDA:i])
        senales[dias[i]] = "compra" if v[i][C] > techo else "venta" if v[i][C] < suelo else ""
    return senales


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


def simular_moneda(moneda, velas, senales, dias, capital, com, des, mantener=False):
    """Versión A (o MANTENER) de una moneda con su propia parte del capital."""
    efectivo, op, ops, curva = capital, None, [], []
    for dia in dias:
        ayer = dia - UN_DIA
        if ayer in senales:  # sin 55 velas previas no se opera (tampoco MANTENER)
            if op and senales[ayer] == "venta" and not mantener:
                efectivo = cerrar(op, dia, velas[dia][A], com, des, "cierre bajo mínimo de 20")
                op = None
            elif not op and (mantener or senales[ayer] == "compra"):
                unidades = efectivo / (velas[dia][A] * (1 + des) * (1 + com))
                op = abrir(moneda, dia, velas[dia][A], unidades, com, des,
                           "comprar y aguantar" if mantener else "cierre sobre máximo de 55")
                efectivo = 0.0
                ops.append(op)
        if op and dia == dias[-1]:
            efectivo = cerrar(op, dia, velas[dia][C], com, des, "fin de tramo")
            op = None
        curva.append(op["unidades"] * velas[dia][C] if op else efectivo)
    return ops, curva


def simular_limites(velas, senales, dias, capital, com, des, lim):
    """Versión B: una sola cuenta para las cuatro monedas.

    - Límite diario: pérdida desde el cierre de ayer. No hay entradas nuevas hasta
      mañana; las posiciones abiertas siguen protegidas por su stop.
    - Límite de caída: desde el mayor cierre de la cuenta, vigilado durante el día con
      el peor caso (todos los mínimos a la vez). Cierra todo y no vuelve a operar en
      el tramo, porque reactivar es decisión del dueño.
    """
    riesgo = lim["riesgo_maximo_por_operacion_pct"] / 100
    max_dia = lim["perdida_maxima_diaria_pct"] / 100
    max_caida = lim["caida_maxima_desde_maximo_pct"] / 100
    efectivo = maximo = cierre_ayer = capital
    abiertas, ops, avisos, curva, expuesto = {}, [], [], [], []
    realizado = dict.fromkeys(MONEDAS, 0.0)
    curvas = {m: [] for m in MONEDAS}
    peor_dia = peor_caida = 0.0
    parado = False

    def valor(dia, campo):
        return efectivo + sum(o["unidades"] * velas[m][dia][campo] for m, o in abiertas.items())

    def salir(m, dia, precio, motivo):
        nonlocal efectivo
        op = abiertas.pop(m)
        efectivo += cerrar(op, dia, precio, com, des, motivo)
        realizado[m] += op["ganancia"]

    def parar(dia):
        nonlocal parado
        parado = True
        avisos.append((dia, "límite de caída: todo cerrado hasta el fin del tramo"))

    for dia in dias:
        ayer = dia - UN_DIA
        limite = maximo * (1 - max_caida)
        # 1) Apertura: límites de cuenta
        en_apertura = valor(dia, A)
        bloqueo_diario = en_apertura <= cierre_ayer * (1 - max_dia)
        if not parado and en_apertura <= limite:
            for m in list(abiertas):
                salir(m, dia, velas[m][dia][A], "límite de caída")
            parar(dia)
        # 2) Apertura: salidas por señal o por abrir bajo el stop
        for m in list(abiertas):
            if senales[m][ayer] == "venta":
                salir(m, dia, velas[m][dia][A], "cierre bajo mínimo de 20")
            elif velas[m][dia][A] <= abiertas[m]["stop"]:
                salir(m, dia, velas[m][dia][A], "stop en apertura")
        # 3) Apertura: entradas. Cada una exige una ruptura en la vela de ayer, así
        #    que tras un stop solo se vuelve con una ruptura nueva.
        cuenta = valor(dia, A)
        for m in MONEDAS:
            if m in abiertas or parado or senales[m].get(ayer) != "compra":
                continue
            if bloqueo_diario:
                avisos.append((dia, f"límite diario: entrada en {m} descartada"))
                continue
            entrada = velas[m][dia][A] * (1 + des)
            stop = entrada * (1 - STOP)
            perdida_unidad = entrada * (1 + com) - stop * (1 - des) * (1 - com)
            unidades = min(cuenta * riesgo / perdida_unidad,
                           max(efectivo, 0) / (entrada * (1 + com)))
            op = abrir(m, dia, velas[m][dia][A], unidades, com, des, "cierre sobre máximo de 55")
            op.update(stop=stop, cuenta_entrada=cuenta)
            efectivo -= op["coste_total"]
            abiertas[m] = op
            ops.append(op)
        # 4) Durante el día: stops con el mínimo
        for m in list(abiertas):
            if velas[m][dia][N] <= abiertas[m]["stop"]:
                salir(m, dia, abiertas[m]["stop"], "stop")
        # 5) Durante el día: límite de caída, vendiendo en el punto en que se toca
        bajo = valor(dia, N)
        if not parado and bajo <= limite:
            arriba = valor(dia, A)
            parte = (arriba - limite) / (arriba - bajo) if arriba > limite else 1.0
            for m in list(abiertas):
                ape, _, mini, _ = velas[m][dia]
                salir(m, dia, ape + parte * (mini - ape), "límite de caída")
            parar(dia)
        peor = min(en_apertura, valor(dia, N))
        peor_dia = min(peor_dia, peor / cierre_ayer - 1)
        peor_caida = min(peor_caida, peor / maximo - 1)
        if peor <= cierre_ayer * (1 - max_dia):
            avisos.append((dia, "límite diario: sin entradas nuevas hasta mañana"))
        # 6) Cierre
        expuesto.append(1 - efectivo / valor(dia, C))
        if dia == dias[-1]:
            for m in list(abiertas):
                salir(m, dia, velas[m][dia][C], "fin de tramo")
        cierre_ayer = valor(dia, C)
        maximo = max(maximo, cierre_ayer)
        curva.append(cierre_ayer)
        for m in MONEDAS:
            latente = (abiertas[m]["unidades"] * velas[m][dia][C] - abiertas[m]["coste_total"]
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


def probar_tramo(velas, senales, dias, capital, com, des, lim):
    res, todas = {}, []
    parte = capital / len(MONEDAS)
    for version in ("A", "MANTENER"):
        ops_v, curvas = [], []
        for m in MONEDAS:
            ops, curva = simular_moneda(m, velas[m], senales[m], dias, parte, com, des,
                                        version == "MANTENER")
            res[version, m] = medir(ops, curva, parte)
            ops_v += ops
            curvas.append(curva)
        res[version, "CONJUNTO"] = medir(ops_v, [sum(v) for v in zip(*curvas)], capital)
        todas += [dict(o, version=version) for o in ops_v]
    ops, curva, curvas, extra = simular_limites(velas, senales, dias, capital, com, des, lim)
    res["B", "CONJUNTO"] = medir(ops, curva, capital)
    for m in MONEDAS:
        res["B", m] = medir([o for o in ops if o["moneda"] == m], curvas[m], capital)
    todas += [dict(o, version="B") for o in ops]
    return res, todas, extra


def mostrar(nombre, dias, res, extra, ops):
    print(f"\n### {nombre}: {dias[0]} a {dias[-1]} ({len(dias)} días)\n")
    print("| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima "
          "| Operaciones | Aciertos | Cerradas por fin de tramo |")
    print("|---|---|---:|---:|---:|---:|---:|---:|")
    for v in ("A", "B", "MANTENER"):
        for m in ["CONJUNTO"] + MONEDAS:
            r = res[v, m]
            ac = (f"{r['aciertos']}/{r['ops']} ({100 * r['aciertos'] / r['ops']:.1f}%)"
                  if r["ops"] else "-")
            print(f"| {v} | {m} | {r['ganancia']:.2f} | {r['ganancia_pct']:.2f}% "
                  f"| {r['caida_pct']:.2f}% | {r['ops']} | {ac} | {r['fin']} |")
    print(f"\nB: dinero invertido de media {extra['exposicion']:.2f}% de la cuenta; "
          f"peor día {extra['peor_dia']:.2f}%; peor caída desde máximo {extra['peor_caida']:.2f}% "
          "(peor caso, con los mínimos del día).")
    print("\nSaltos de límites de cuenta en B (3% diario y 15% de caída):",
          "ninguno." if not extra["avisos"] else "\n")
    for dia, texto in extra["avisos"]:
        print(f"- {dia}: {texto}")
    stops = [o for o in ops if o["version"] == "B" and o["motivo_salida"].startswith("stop")]
    print("\nStops del 20% en B (riesgo del 1% por operación):", "ninguno." if not stops else "\n")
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
    p.add_argument("--capital", type=float, default=10000.0, help="USDT al empezar cada tramo")
    p.add_argument("--tramo", choices=["ajuste", "examen", "ambos"], default="ajuste")
    p.add_argument("--csv", help="guarda aquí la lista de operaciones")
    a = p.parse_args()

    lim = json.loads(Path(a.limites).read_text())
    velas = {m: leer_velas(Path(a.datos) / f"{m}USDT_1d.csv") for m in MONEDAS}
    fines = {max(v) for v in velas.values()}
    if len(fines) != 1:
        raise SystemExit(f"Las monedas no acaban el mismo día: {fines}")
    senales = {m: calcular_senales(v) for m, v in velas.items()}
    inicio, fin = min(min(v) for v in velas.values()), fines.pop()
    calendario = [inicio + i * UN_DIA for i in range((fin - inicio).days + 1)]
    n = int(len(calendario) * PARTE_AJUSTE)
    primero = min(min(s) for s in senales.values()) + UN_DIA
    tramos = {"ajuste": [d for d in calendario[:n] if d >= primero], "examen": calendario[n:]}
    print(f"Datos: {inicio} a {fin}. Corte: el examen empieza el {calendario[n]}.")
    print(f"Comisión {100 * a.comision:.3f}% y deslizamiento {100 * a.deslizamiento:.3f}% por lado. "
          f"Capital {a.capital:.0f} USDT por tramo.")
    for m in MONEDAS:
        print(f"- {m}: {len(velas[m])} velas desde {min(velas[m])}; operable desde "
              f"{min(senales[m]) + UN_DIA}")
    filas = []
    for nombre, dias in tramos.items():
        if a.tramo in (nombre, "ambos"):
            res, ops, extra = probar_tramo(velas, senales, dias, a.capital, a.comision,
                                           a.deslizamiento, lim)
            mostrar(nombre.upper(), dias, res, extra, ops)
            filas += [dict(o, tramo=nombre) for o in ops]
    if a.csv:
        guardar_csv(a.csv, filas)


if __name__ == "__main__":
    main()
