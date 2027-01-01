"""Idea 004 - Rotación: cada lunes, la moneda que más ha subido en 90 días.

Se ordena con el cierre del domingo (UTC) y se opera en la apertura del lunes.
Solo usa la biblioteca estándar. No se conecta a ningún sitio.

Versiones:
  A         señal pura, 100% del capital en la elegida.
  B         misma señal, con stop, tamaño por riesgo y limites.json.
  B-vende   como B, pero vendiendo también al perder un 3% en el día (informativa).
  CUATRO    comprar y aguantar las cuatro, 25% del capital inicial a cada una.
  BTC       comprar y aguantar solo BTC.
"""
import argparse
import csv
import json
from datetime import date, timedelta
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
MONEDAS = ["BTC", "ETH", "SOL", "BNB"]
VENTANA = 90
STOP = 0.20
PARTE_AJUSTE = 0.70
UN_DIA = timedelta(days=1)


# ---------- datos y señal ----------
def leer_velas(ruta):
    """Devuelve {fecha: (apertura, maximo, minimo, cierre)}; falla si hay huecos."""
    velas, anterior = {}, None
    with open(ruta, newline="") as f:
        for fila in csv.DictReader(f):
            dia = date.fromisoformat(fila["fecha_utc"])
            if anterior and dia != anterior + UN_DIA:
                raise SystemExit(f"{ruta}: hueco, repetida o desorden en {dia}")
            a, x, n, c = (float(fila[k]) for k in ("apertura", "maximo", "minimo", "cierre"))
            if not (0 < n <= min(a, c) and max(a, c) <= x):
                raise SystemExit(f"{ruta}: vela incoherente en {dia}")
            velas[dia] = (a, x, n, c)
            anterior = dia
    if not velas:
        raise SystemExit(f"{ruta}: sin datos")
    return velas


def subida(velas_moneda, domingo):
    """Subida en 90 días con el cierre del domingo, o None si falta historia."""
    antes = velas_moneda.get(domingo - timedelta(days=VENTANA))
    return velas_moneda[domingo][3] / antes[3] - 1 if antes else None


def elegir(velas, lunes):
    """(moneda o None, subida) usando solo cierres hasta el domingo anterior."""
    subidas = [(subida(velas[m], lunes - UN_DIA), m) for m in MONEDAS
               if subida(velas[m], lunes - UN_DIA) is not None]
    mejor, moneda = max(subidas, key=lambda s: s[0])
    return (moneda if mejor > 0 else None), mejor


# ---------- operaciones ----------
def simular(velas, dias, capital, com, des, lim=None, vende_diario=False):
    """Rotación. Sin lim es la versión A; con lim, la B.

    Al perder un 3% en el día, B no compra hasta mañana pero conserva lo que tiene;
    con vende_diario=True además lo vende y espera al lunes siguiente.
    """
    con_limites = lim is not None
    if con_limites:
        riesgo = lim["riesgo_maximo_por_operacion_pct"] / 100
        max_dia = lim["perdida_maxima_diaria_pct"] / 100
        max_caida = lim["caida_maxima_desde_maximo_pct"] / 100
    efectivo = maximo = cierre_ayer = capital
    op, ops, avisos, curva, invertido = None, [], [], [], []
    semanas = dict.fromkeys(MONEDAS + ["USDT"], 0)
    peor_dia = peor_caida = 0.0
    parado = False

    def valor(dia, campo):
        return efectivo + (op["unidades"] * velas[op["moneda"]][dia][campo] if op else 0.0)

    def salir(dia, base, motivo):
        nonlocal efectivo, op
        precio = base * (1 - des)
        ingreso = op["unidades"] * precio * (1 - com)
        efectivo += ingreso
        op.update(fecha_salida=dia, precio_salida=precio, motivo_salida=motivo,
                  ganancia=ingreso - op["coste_total"],
                  ganancia_pct=100 * (ingreso / op["coste_total"] - 1))
        op["comisiones"] += op["unidades"] * precio * com
        op["deslizamiento"] += op["unidades"] * (base - precio)
        op["camino"].append(efectivo / op["cuenta_entrada"])
        op = None

    for dia in dias:
        en_apertura = valor(dia, 0)
        bloqueo_diario = False
        # 1) Apertura: límites con lo que se sabe en ese momento
        if con_limites and not parado:
            bloqueo_diario = en_apertura <= cierre_ayer * (1 - max_dia)
            if en_apertura <= maximo * (1 - max_caida):
                if op:
                    salir(dia, velas[op["moneda"]][dia][0], "límite de caída")
                parado = True
                avisos.append((dia, "caída máxima: todo cerrado hasta el fin del tramo"))
            elif bloqueo_diario and op and vende_diario:
                salir(dia, velas[op["moneda"]][dia][0], "límite diario")
        # 2) Apertura del lunes: cambio de moneda
        elegida, fuerza, es_lunes = None, None, dia.weekday() == 0
        if es_lunes:
            elegida, fuerza = elegir(velas, dia)
            semanas[elegida or "USDT"] += 1
            if op and op["moneda"] != elegida:
                salir(dia, velas[op["moneda"]][dia][0],
                      f"rotación a {elegida}" if elegida else "ninguna en positivo")
        # 3) Apertura: hueco por debajo del stop (espera al lunes siguiente)
        salto_ahora = False
        if con_limites and op and velas[op["moneda"]][dia][0] <= op["stop"]:
            salir(dia, velas[op["moneda"]][dia][0], "stop en apertura")
            salto_ahora = True
        # 4) Apertura del lunes: compra
        if elegida and not op and not parado and not bloqueo_diario and not salto_ahora:
            base = velas[elegida][dia][0]
            entrada = base * (1 + des)
            stop = entrada * (1 - STOP) if con_limites else ""
            unidades = efectivo / (entrada * (1 + com))
            if con_limites:
                perdida_unidad = entrada * (1 + com) - stop * (1 - des) * (1 - com)
                unidades = min(unidades, efectivo * riesgo / perdida_unidad)
            op = {"moneda": elegida, "fecha_entrada": dia, "precio_entrada": entrada,
                  "unidades": unidades, "stop": stop, "cuenta_entrada": efectivo,
                  "coste_total": unidades * entrada * (1 + com),
                  "comisiones": unidades * entrada * com,
                  "deslizamiento": unidades * (entrada - base), "camino": [],
                  "motivo_entrada": f"primera en 90 días ({100 * fuerza:+.1f}%)"}
            efectivo -= op["coste_total"]
            ops.append(op)
        # 5) Durante el día: stop y límite de caída; salta antes el precio más alto
        bajo = valor(dia, 2)
        if con_limites and op:
            minimo = velas[op["moneda"]][dia][2]
            precio_limite = (maximo * (1 - max_caida) - efectivo) / op["unidades"]
            precio_diario = ((cierre_ayer * (1 - max_dia) - efectivo) / op["unidades"]
                             if vende_diario else 0.0)
            salto = max(op["stop"], precio_limite, precio_diario)
            if minimo <= salto:
                por_limite = precio_limite == salto
                motivo = ("límite de caída" if por_limite else
                          "stop" if op["stop"] == salto else "límite diario")
                # tras pagar la entrada, el límite puede quedar ya sobre la apertura
                salto = min(salto, velas[op["moneda"]][dia][0])
                salir(dia, salto, motivo)
                bajo = efectivo
                if por_limite:
                    parado = True
                    avisos.append((dia, "caída máxima: todo cerrado hasta el fin del tramo"))
        peor = min(en_apertura, bajo)
        peor_dia = min(peor_dia, peor / cierre_ayer - 1)
        peor_caida = min(peor_caida, peor / maximo - 1)
        if con_limites and peor <= cierre_ayer * (1 - max_dia):
            avisos.append((dia, f"pérdida diaria ({100 * (peor / cierre_ayer - 1):.2f}% en el "
                                "peor momento): sin compras nuevas hasta mañana"))
        # 6) Cierre
        invertido.append(1 - efectivo / valor(dia, 3))
        if op and dia == dias[-1]:
            salir(dia, velas[op["moneda"]][dia][3], "fin de tramo")
        cierre_ayer = valor(dia, 3)
        if op:
            op["camino"].append(cierre_ayer / op["cuenta_entrada"])
        maximo = max(maximo, cierre_ayer)
        curva.append(cierre_ayer)
    extra = {"avisos": avisos, "peor_dia": 100 * peor_dia, "peor_caida": 100 * peor_caida,
             "invertido": 100 * sum(invertido) / len(invertido), "semanas": semanas}
    return ops, curva, extra


def mantener(velas, dias, capital, com, des, monedas):
    """Comprar y aguantar. Cada moneda se compra el primer lunes en que tiene 90 días."""
    parte, curvas, ops = capital / len(monedas), [], []
    for m in monedas:
        v, unidades, curva = velas[m], 0.0, []
        for dia in dias:
            if not unidades and dia.weekday() == 0 and subida(v, dia - UN_DIA) is not None:
                entrada = v[dia][0] * (1 + des)
                unidades = parte / (entrada * (1 + com))
                op = {"moneda": m, "fecha_entrada": dia, "precio_entrada": entrada,
                      "unidades": unidades, "cuenta_entrada": parte, "coste_total": parte,
                      "comisiones": unidades * entrada * com,
                      "deslizamiento": unidades * (entrada - v[dia][0]),
                      "motivo_entrada": "comprar y aguantar"}
            curva.append(unidades * v[dia][3] if unidades else parte)
        salida = v[dias[-1]][3] * (1 - des)
        curva[-1] = unidades * salida * (1 - com)
        op.update(fecha_salida=dias[-1], precio_salida=salida, motivo_salida="fin de tramo",
                  ganancia=curva[-1] - parte, ganancia_pct=100 * (curva[-1] / parte - 1))
        op["comisiones"] += unidades * salida * com
        op["deslizamiento"] += unidades * (v[dias[-1]][3] - salida)
        op["camino"] = [x / parte for x in curva]
        ops.append(op)
        curvas.append(curva)
    return ops, [sum(x) for x in zip(*curvas)], {}


# ---------- medidas ----------
def caida_maxima(curva, inicio):
    maximo, caida = inicio, 0.0
    for v in curva:
        maximo = max(maximo, v)
        caida = min(caida, v / maximo - 1)
    return 100 * caida


def encadenar(ops):
    """Curva de la cuenta contando solo los días dentro de estas operaciones."""
    nivel, curva = 1.0, []
    for o in ops:
        curva += [nivel * x for x in o["camino"]]
        nivel = curva[-1]
    return curva


def fila(version, nombre, ganancia, pct, caida, ops):
    n, ac = len(ops), sum(o["ganancia"] > 0 for o in ops)
    fin = sum(o["motivo_salida"] == "fin de tramo" for o in ops)
    aciertos = f"{ac}/{n} ({100 * ac / n:.1f}%)" if n else "-"
    print(f"| {version} | {nombre} | {ganancia:.2f} | {pct:.2f}% | {caida:.2f}% "
          f"| {n} | {aciertos} | {fin} |")


def probar(nombre, velas, dias, capital, com, des, lim):
    def todas(c, d):
        return {"A": simular(velas, dias, capital, c, d),
                "B": simular(velas, dias, capital, c, d, lim),
                "B-vende": simular(velas, dias, capital, c, d, lim, True),
                "CUATRO": mantener(velas, dias, capital, c, d, MONEDAS),
                "BTC": mantener(velas, dias, capital, c, d, ["BTC"])}
    res, gratis = todas(com, des), todas(0.0, 0.0)

    print(f"\n### {nombre.upper()}: {dias[0]} a {dias[-1]} ({len(dias)} días)\n")
    print("| Versión | Moneda | Ganancia neta (USDT) | Ganancia neta | Caída máxima "
          "| Operaciones | Aciertos | Cerradas por fin de tramo |")
    print("|---|---|---:|---:|---:|---:|---:|---:|")
    for v, (ops, curva, _) in res.items():
        fila(v, "CONJUNTO", curva[-1] - capital, 100 * (curva[-1] / capital - 1),
             caida_maxima(curva, capital), ops)
        for m in MONEDAS if v not in ("BTC", "B-vende") else []:
            de_m = [o for o in ops if o["moneda"] == m]
            camino = encadenar(de_m)
            fila(v, m, sum(o["ganancia"] for o in de_m),
                 100 * (camino[-1] - 1) if camino else 0.0, caida_maxima(camino, 1.0), de_m)

    print("\n| Versión | Comisiones (USDT) | Deslizamiento (USDT) | Ganancia sin costes "
          "| Ganancia neta | Diferencia (puntos) |")
    print("|---|---:|---:|---:|---:|---:|")
    for v, (ops, curva, _) in res.items():
        bruta, neta = (100 * (c[-1] / capital - 1) for c in (gratis[v][1], curva))
        print(f"| {v} | {sum(o['comisiones'] for o in ops):.2f} "
              f"| {sum(o['deslizamiento'] for o in ops):.2f} | {bruta:.2f}% | {neta:.2f}% "
              f"| {bruta - neta:.2f} |")

    semanas = res["A"][2]["semanas"]
    print("\nLunes en que salió elegida:", ", ".join(f"{k} {n}" for k, n in semanas.items()))
    for v in ("A", "B"):
        ops, _, e = res[v]
        mejores = sorted((o["ganancia"] for o in ops), reverse=True)[:3]
        print(f"{v}: invertido de media {e['invertido']:.2f}% de la cuenta; peor día "
              f"{e['peor_dia']:.2f}% y peor caída {e['peor_caida']:.2f}% con los mínimos del día; "
              f"las 3 mejores operaciones suman {sum(mejores):.2f} USDT.")
    print("\nLímites de cuenta en B:", "no saltó ninguno" if not res["B"][2]["avisos"] else "")
    for dia, texto in res["B"][2]["avisos"]:
        print(f"- {dia}: {texto}")
    stops = [o for o in res["B"][0] if o["motivo_salida"].startswith("stop")]
    print(f"\nStops en B: {len(stops)}")
    for o in stops:
        print(f"- {o['fecha_salida']} {o['moneda']}: {o['motivo_salida']}, {o['ganancia']:.2f} USDT "
              f"({100 * o['ganancia'] / o['cuenta_entrada']:.2f}% de la cuenta al entrar)")
    return [dict(o, tramo=nombre, version=v) for v, (ops, _, _) in res.items() for o in ops]


def guardar_csv(ruta, filas):
    campos = ["tramo", "version", "moneda", "fecha_entrada", "precio_entrada", "unidades", "stop",
              "cuenta_entrada", "motivo_entrada", "fecha_salida", "precio_salida", "motivo_salida",
              "coste_total", "comisiones", "deslizamiento", "ganancia", "ganancia_pct"]
    with open(ruta, "w", newline="") as f:
        w = csv.DictWriter(f, campos, restval="", extrasaction="ignore")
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
    inicio, fin = min(min(v) for v in velas.values()), fines.pop()
    calendario = [inicio + timedelta(days=i) for i in range((fin - inicio).days + 1)]
    n = int(len(calendario) * PARTE_AJUSTE)
    print(f"Datos: {inicio} a {fin}. Corte: el examen empieza el {calendario[n]}.")
    print(f"Comisión {100 * a.comision:.3f}% y deslizamiento {100 * a.deslizamiento:.3f}% por lado. "
          f"Capital {a.capital:.0f} USDT por tramo.")
    for m in MONEDAS:
        print(f"{m}: {len(velas[m])} velas desde {min(velas[m])}")
    filas = []
    for nombre, dias in (("ajuste", calendario[:n]), ("examen", calendario[n:])):
        if a.tramo in (nombre, "ambos"):
            # se mide desde el primer lunes en que alguna moneda tiene 90 días de historia
            primero = next(d for d in dias if d.weekday() == 0 and
                           any(subida(velas[m], d - UN_DIA) is not None
                               for m in MONEDAS if d - UN_DIA in velas[m]))
            filas += probar(nombre, velas, [d for d in dias if d >= primero],
                            a.capital, a.comision, a.deslizamiento, lim)
    if a.csv:
        guardar_csv(a.csv, filas)


if __name__ == "__main__":
    main()
