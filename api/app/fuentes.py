"""APIs públicas y gratuitas de información de medicamentos (sin clave).

- PubMed (NCBI E-utilities): artículos. Sin clave hasta 3 peticiones/s.
- openFDA: fichas técnicas de EE. UU. (drug/label) y notificaciones de efectos adversos (FAERS).
- ClinicalTrials.gov v2: ensayos clínicos.
- RxNorm (NLM RxNav): identificador normalizado de un principio activo.

Todas reciben nombres de fármacos, nunca datos de pacientes.
"""
import httpx

TIEMPO = httpx.Timeout(15.0)
CABECERAS = {"User-Agent": "taller-spfc-plantilla/0.1"}


def _get(url: str, params: dict) -> dict:
    r = httpx.get(url, params=params, timeout=TIEMPO, headers=CABECERAS)
    if r.status_code == 404:  # openFDA contesta 404 cuando no encuentra nada
        return {}
    r.raise_for_status()
    return r.json()


def buscar_pubmed(consulta: str, maximo: int = 5) -> list[dict]:
    base = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"
    ids = _get(f"{base}/esearch.fcgi", {"db": "pubmed", "term": consulta, "retmax": maximo,
                                         "retmode": "json", "sort": "relevance"})
    pmids = ids.get("esearchresult", {}).get("idlist", [])
    if not pmids:
        return []
    res = _get(f"{base}/esummary.fcgi", {"db": "pubmed", "id": ",".join(pmids), "retmode": "json"})
    salida = []
    for pmid in pmids:
        a = res.get("result", {}).get(pmid, {})
        salida.append({"pmid": pmid, "titulo": a.get("title"), "revista": a.get("source"),
                       "fecha": a.get("pubdate"), "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"})
    return salida


def ficha_openfda(principio_activo: str) -> dict:
    d = _get("https://api.fda.gov/drug/label.json",
             {"search": f'openfda.generic_name:"{principio_activo}"', "limit": 1})
    if not d.get("results"):
        return {"encontrado": False, "principio_activo": principio_activo}
    f = d["results"][0]

    def sec(k, n=1500):
        v = f.get(k)
        return v[0][:n] if v else None

    return {"encontrado": True, "principio_activo": principio_activo,
            "advertencia_recuadro": sec("boxed_warning"), "indicaciones": sec("indications_and_usage"),
            "posologia": sec("dosage_and_administration"), "contraindicaciones": sec("contraindications"),
            "interacciones": sec("drug_interactions"), "renal": sec("use_in_specific_populations"),
            "fuente": "openFDA drug/label (ficha técnica de EE. UU., en inglés)"}


def efectos_adversos_openfda(principio_activo: str, maximo: int = 10) -> list[dict]:
    d = _get("https://api.fda.gov/drug/event.json",
             {"search": f'patient.drug.openfda.generic_name:"{principio_activo}"',
              "count": "patient.reaction.reactionmeddrapt.exact", "limit": maximo})
    return [{"reaccion": x["term"], "notificaciones": x["count"]} for x in d.get("results", [])]


def buscar_ensayos(condicion: str, intervencion: str = "", maximo: int = 5) -> list[dict]:
    params = {"query.cond": condicion, "pageSize": maximo, "format": "json"}
    if intervencion:
        params["query.intr"] = intervencion
    d = _get("https://clinicaltrials.gov/api/v2/studies", params)
    salida = []
    for s in d.get("studies", []):
        p = s.get("protocolSection", {})
        ident = p.get("identificationModule", {})
        nct = ident.get("nctId")
        salida.append({"nct": nct, "titulo": ident.get("briefTitle"),
                       "estado": p.get("statusModule", {}).get("overallStatus"),
                       "url": f"https://clinicaltrials.gov/study/{nct}"})
    return salida


def rxnorm(nombre: str) -> dict:
    d = _get("https://rxnav.nlm.nih.gov/REST/rxcui.json", {"name": nombre, "search": 2})
    ids = d.get("idGroup", {}).get("rxnormId", [])
    return {"nombre": nombre, "rxcui": ids[0] if ids else None}
