"""Compara ajustes con datos reales de BingX y manda el resumen a Telegram. No opera.
Start Command temporal: `python compare.py long` (o short). Al terminar, vuelve a `python main.py`."""
import os, sys, time
import bot, exchange, yc
from strategy import trend_series

TOP, DAYS = 150, 14
BASE = {"VOL": yc.VOL, "RR": yc.RR, "FUND_LONG": yc.FUND_LONG, "FUND_SHORT": yc.FUND_SHORT}
VARIANTS = [("actual", {}, False), ("volumen x3", {"VOL": 3.0}, False), ("TP 1,5R", {"RR": 1.5}, False),
            ("TP 3R", {"RR": 3.0}, False), ("sin funding", {"FUND_LONG": 1.0, "FUND_SHORT": -1.0}, False),
            ("filtro BTC", {}, True)]

def stats(trades):
    r = [x[2] for x in trades]
    return f"{len(r)} ops, {sum(r) / len(r):+.3f}R" if r else "0 ops"

def run(side):
    s = 1 if side == "long" else -1
    btc = exchange.klines("BTC-USDT", yc.TF, (DAYS + 2) * yc.PER_DAY)
    trend = dict(zip((k[0] for k in btc), trend_series(btc, yc.TF, 50)))
    res = {name: [] for name, _, _ in VARIANTS}
    syms = exchange.symbols(yc.MIN_VOL)[:TOP]
    for n, sym in enumerate(syms, 1):
        bot.log.info("%d/%d %s", n, len(syms), sym)
        try:
            c = exchange.klines(sym, yc.TF, (DAYS + 1) * yc.PER_DAY)
            data = exchange._get("/openApi/swap/v2/quote/fundingRate", {"symbol": sym, "limit": 1000})
            rates = sorted((int(x["fundingTime"]), float(x["fundingRate"])) for x in data)
        except (RuntimeError, KeyError, ValueError) as e:
            bot.log.warning("%s: %s", sym, e)
            continue
        for name, change, use_btc in VARIANTS:
            for k, v in {**BASE, **change}.items():
                setattr(yc, k, v)
            found = yc.signals(c, s)
            if use_btc:
                found = [(i, sl) for i, sl in found if trend.get(c[i][0]) == s]
            res[name] += [(*x, sym) for x in yc.simulate(c, found, rates, s)]
    out = [f"Comparación {side.upper()}: {len(syms)} monedas, {DAYS} días (media por operación, con costes)"]
    half = time.time() * 1000 - DAYS * yc.DAY / 2
    for name, change, _ in VARIANTS:
        for k, v in {**BASE, **change}.items():
            setattr(yc, k, v)
        tr = yc.limits(res[name])
        out.append(f"{name}: {stats(tr)}\n   1ª mitad {stats([x for x in tr if x[0] < half])} | "
                   f"2ª mitad {stats([x for x in tr if x[0] >= half])}")
    return "\n".join(out)

if __name__ == "__main__":
    side = sys.argv[1] if len(sys.argv) > 1 else "long"
    bot.TOKEN = os.getenv(f"TELEGRAM_TOKEN_YC_{side.upper()}", "").strip()
    text = run(side)
    print(text, flush=True)
    if bot.TOKEN and bot.CHAT:
        bot.send(text)
    while True:            # evita que Railway lo reinicie y repita la prueba
        time.sleep(3600)
