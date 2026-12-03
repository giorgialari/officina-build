#!/usr/bin/env python3
"""Lancia «Collaudo e rilascio» (rilascio.yml) per un commit di memdoria e aspetta che finisca. Lo usa Jenkins
(jenkins/rilascio.Jenkinsfile); va anche da terminale. Non pubblica niente: con solo_collaudo spento i pacchetti firmati
restano allegati CIFRATI alla corsa (3 giorni) e si pubblicano dal Mac con scripts/scarica-e-pubblica.sh <corsa> <codice>.
  GH_TOKEN=… lancia-e-aspetta.py <commit completo> <solo_collaudo: true|false> [versioni]
Il token serve per lanciare e per leggere senza il limite di 60 letture l'ora: basta Actions in lettura e scrittura su
officina-build. Esce con 0 solo se la corsa è verde."""
import datetime as dt, json, os, sys, time, urllib.request

REPO = "giorgialari/officina-build"
API = f"https://api.github.com/repos/{REPO}"
OGNI = 150          # secondi tra un controllo e l'altro
MASSIMO = 8 * 3600  # dopo 8 ore si smette di aspettare (la corsa su GitHub resta)


def chiama(metodo, percorso, dati=None):
    r = urllib.request.Request(API + percorso, method=metodo, data=json.dumps(dati).encode() if dati is not None else None,
                               headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                                        "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"})
    for prova in range(5):
        try:
            with urllib.request.urlopen(r, timeout=60) as risposta:
                corpo = risposta.read()
                return json.loads(corpo) if corpo else None
        except urllib.error.HTTPError as e:
            if e.code < 500 or prova == 4:
                raise SystemExit(f"GitHub ha risposto {e.code} a {metodo} {percorso}: {e.read()[:300].decode(errors='replace')}")
        except OSError:
            if prova == 4:
                raise
        time.sleep(20)


def main():
    if len(sys.argv) < 3 or not os.environ.get("GH_TOKEN"):
        raise SystemExit(__doc__)
    commit, solo, versioni = sys.argv[1], sys.argv[2].lower() == "true", (sys.argv[3] if len(sys.argv) > 3 else "")
    if len(commit) != 40:
        raise SystemExit("Serve il commit completo (40 caratteri), così la corsa è proprio quella e resta quella")
    titolo = f"{'Collaudo' if solo else 'Collaudo e rilascio'} · {commit}"
    partenza = dt.datetime.now(dt.timezone.utc) - dt.timedelta(seconds=30)
    chiama("POST", "/actions/workflows/rilascio.yml/dispatches",
           {"ref": "main", "inputs": {"riferimento": commit, "solo_collaudo": "true" if solo else "false", "versioni": versioni}})
    print(f"Lanciato su officina-build: «{titolo}»", flush=True)

    corsa = None
    for _ in range(24):
        time.sleep(10)
        dopo = partenza.strftime("%Y-%m-%dT%H:%M:%SZ")
        for r in chiama("GET", f"/actions/workflows/rilascio.yml/runs?event=workflow_dispatch&per_page=20&created=%3E%3D{dopo}")["workflow_runs"]:
            if r["display_title"] == titolo:
                corsa = r
                break
        if corsa:
            break
    if not corsa:
        raise SystemExit("La corsa non compare su officina-build dopo 4 minuti: guarda https://github.com/" + REPO + "/actions")
    print(f"Corsa {corsa['id']}: {corsa['html_url']}", flush=True)
    with open("corsa-officina.txt", "w") as f:
        f.write(f"{corsa['id']} {corsa['html_url']}\n")

    visti, fine = {}, time.time() + MASSIMO
    while True:
        corsa = chiama("GET", f"/actions/runs/{corsa['id']}")
        for j in chiama("GET", f"/actions/runs/{corsa['id']}/jobs?per_page=100")["jobs"]:
            stato = j["conclusion"] or j["status"]
            if visti.get(j["name"]) != stato:
                visti[j["name"]] = stato
                print(f"  {j['name']}: {stato}", flush=True)
        if corsa["status"] == "completed":
            break
        if time.time() > fine:
            raise SystemExit(f"Dopo {MASSIMO // 3600} ore la corsa non è finita: smetto di aspettare ({corsa['html_url']})")
        time.sleep(OGNI)

    esito = corsa["conclusion"]
    print(f"\nEsito di officina-build: {esito} ({corsa['html_url']})", flush=True)
    if esito != "success":
        raise SystemExit(1)
    if not solo:
        print(f"Pronto da pubblicare, niente è stato pubblicato. Dal tuo Mac, entro 3 giorni (poi GitHub cancella i pacchetti):\n"
              f"  bash scripts/scarica-e-pubblica.sh {corsa['id']} <cartella del codice di Memdoria>")


if __name__ == "__main__":
    main()
