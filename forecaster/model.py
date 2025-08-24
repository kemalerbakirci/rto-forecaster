import math

def _lin_reg(points):
    # points: list of (x_mb, y_sec)
    n = float(len(points))
    sx = sum(x for x,_ in points)
    sy = sum(y for _,y in points)
    sxx = sum(x*x for x,_ in points)
    sxy = sum(x*y for x,y in points)
    denom = n*sxx - sx*sx
    m = (n*sxy - sx*sy) / denom if denom else 0.0
    b = (sy - m*sx) / n if n else 0.0
    err = sum((m*x+b - y)**2 for x,y in points)
    return {"type":"linear", "m":m, "b":b, "sse":err}

def _pow_reg(points):
    # y = a * x^b  -> log y = log a + b log x
    pts = [(math.log(max(1e-6,x)), math.log(max(1e-6,y))) for x,y in points]
    n = float(len(pts))
    sx = sum(x for x,_ in pts); sy = sum(y for _,y in pts)
    sxx = sum(x*x for x,_ in pts); sxy = sum(x*y for x,y in pts)
    denom = n*sxx - sx*sx
    b = (n*sxy - sx*sy) / denom if denom else 0.0
    loga = (sy - b*sx)/n if n else 0.0
    a = math.exp(loga)
    # compute SSE in original space
    err = sum((a*(x**b) - y)**2 for x,y in points)
    return {"type":"power", "a":a, "b":b, "sse":err}

def fit_and_forecast(samples, target_mb):
    pts = [(s["mb"], s["seconds"]) for s in samples if s["mb"]>0 and s["seconds"]>0]
    lin = _lin_reg(pts)
    pwr = _pow_reg(pts)
    best = lin if lin["sse"] <= pwr["sse"] else pwr
    if best["type"]=="linear":
        y = max(0.0, best["m"]*target_mb + best["b"])
    else:
        y = best["a"]*(target_mb**best["b"])
    return {"models":{"linear":lin,"power":pwr},"best_model":best["type"],"forecast_seconds":y}