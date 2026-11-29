"""Muestreador de la fase C: lee /proc cada 5 s: CPU total del equipo, CPU y RSS de uvicorn y CPU de Locust.

Uso: python monitor.py <pid_uvicorn> <salida.csv>   (se detiene con SIGTERM)
"""
import csv
import os
import signal
import sys
import time

PID, SALIDA = int(sys.argv[1]), sys.argv[2]
HZ = os.sysconf("SC_CLK_TCK")
seguir = True
signal.signal(signal.SIGTERM, lambda *_: globals().__setitem__("seguir", False))


def total():
    v = list(map(int, open("/proc/stat").readline().split()[1:]))
    return sum(v), v[3] + v[4]


def cpu_pid(pid):
    try:
        c = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
        return int(c[11]) + int(c[12])
    except OSError:
        return 0


def rss_mb(pid):
    try:
        for linea in open(f"/proc/{pid}/status"):
            if linea.startswith("VmRSS"):
                return int(linea.split()[1]) / 1024
    except OSError:
        pass
    return 0.0


def locust_pids():
    out = []
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                if b"locust" in open(f"/proc/{p}/cmdline", "rb").read() and int(p) != os.getpid():
                    out.append(int(p))
            except OSError:
                pass
    return out


with open(SALIDA, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["hora", "cpu_total_pct", "cpu_uvicorn_pct_hilo", "rss_uvicorn_mb", "cpu_locust_pct_hilo"])
    t0, i0 = total()
    u0 = cpu_pid(PID)
    l0 = {p: cpu_pid(p) for p in locust_pids()}
    m0 = time.monotonic()
    while seguir:
        time.sleep(5)
        t1, i1 = total()
        u1 = cpu_pid(PID)
        l1 = {p: cpu_pid(p) for p in locust_pids()}
        dt = time.monotonic() - m0
        cpu_t = 100 * (1 - (i1 - i0) / max(1, t1 - t0))
        cpu_u = 100 * (u1 - u0) / HZ / dt
        cpu_l = 100 * sum(l1[p] - l0.get(p, l1[p]) for p in l1) / HZ / dt
        w.writerow([time.strftime("%H:%M:%S"), round(cpu_t, 1), round(cpu_u, 1), round(rss_mb(PID)), round(cpu_l, 1)])
        f.flush()
        t0, i0, u0, l0, m0 = t1, i1, u1, l1, time.monotonic()
