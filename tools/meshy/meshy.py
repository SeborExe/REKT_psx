"""Klient Meshy: zleca zadanie, czeka na wynik i pobiera pliki.

    python meshy.py KATALOG RODZAJ '{"parametr": ...}'      np. text-to-image, image-to-3d, rigging

Klucz API dokłada środowisko (nagłówek Authorization) albo zmienna MESHY_API_KEY. Nie zapisuj go w repozytorium.
Każde zlecenie zużywa kredyty. W KATALOG powstają: zadanie.json (opis zadania) i pobrane pliki.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

API = "https://api.meshy.ai/openapi/v2/"
HOST = "https://assets.meshy.ai/"


def call(path, body=None):
    head = {"Content-Type": "application/json", "User-Agent": "game-tools"}
    if os.environ.get("MESHY_API_KEY"):
        head["Authorization"] = "Bearer " + os.environ["MESHY_API_KEY"]
    try:
        with urllib.request.urlopen(urllib.request.Request(API + path, None if body is None else json.dumps(body).encode(), head), timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit("Meshy %d: %s" % (e.code, e.read().decode()[:600]))


def links(x, name=""):
    """Wszystkie adresy z wyniku zadania razem z nazwami pól."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from links(v, (name + "_" + k).strip("_"))
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from links(v, "%s_%d" % (name, i))
    elif isinstance(x, str) and x.startswith(HOST):
        yield name, x


def run(folder, kind, body, wait=900):
    os.makedirs(folder, exist_ok=True)
    note = os.path.join(folder, "zadanie.json")
    task = json.load(open(note)) if os.path.exists(note) else call(kind, body)  # przerwane czekanie nie płaci drugi raz
    end = time.time() + wait
    while True:
        with open(note, "w") as f:
            json.dump(task, f, indent=1)
        if task["status"] in ("SUCCEEDED", "FAILED", "CANCELED"):
            break
        if time.time() > end:
            raise SystemExit("zadanie dalej trwa: " + task["id"])
        time.sleep(4)
        task = call("tasks/" + task["id"])
    print(folder, task["status"], "kredyty:", task.get("consumed_credits"), task.get("task_error") or "", flush=True)
    if task["status"] != "SUCCEEDED":
        raise SystemExit(1)
    files = {}
    for name, url in links(task["output"]):
        files[name] = os.path.join(folder, name + os.path.splitext(url.split("?")[0])[1])
        if not os.path.exists(files[name]):
            urllib.request.urlretrieve(url, files[name])
            print("  ", files[name], os.path.getsize(files[name]) // 1024, "kB", flush=True)
    return task, files


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]))
