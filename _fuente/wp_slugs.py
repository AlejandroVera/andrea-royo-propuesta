"""Adapta las plantillas de elementor/ a las URLs que ya existen en andrearoyopsicologia.com.

Mantiene las URLs actuales (Google Ads y el SEO ya apuntan a ellas) y crea solo las páginas nuevas.
Salida: elementor/wp/*.json y elementor/wp/_mapa.json (plantilla → página de WordPress).
"""
import json, re
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SRC, OUT = RAIZ / "elementor", RAIZ / "elementor" / "wp"
OUT.mkdir(exist_ok=True)

SLUGS = {  # slug de la propuesta → slug real en WordPress
    "andrea-royo": "sobre-mi",
    "equipo": "mi-equipo",
    "olga-torres": "olga",
    "elena-llopico": "elena",
    "nerea-rascado": "nerea",
    "terapia-toc-online": "toc",
    "terapia-pareja-zaragoza": "terapia-de-pareja-presencial",
    "terapia-individual-zaragoza": "terapia-individual-presencial",
    "terapia-individual-online": "terapia-individual",
    "dependencia-emocional-zaragoza": "dependencia-emocional",
    "aviso-legal": "aviso-legal-y-condiciones-generales-de-uso",
    "politica-privacidad": "politica-de-privacidad-del-sitio-web",
    "politica-cookies": "politica-de-cookies",
}

# plantilla → (tipo, id existente o None si hay que crearla, slug)
MAPA = {
    "index": ("page", 26, ""),
    "andrea-royo": ("page", 184, "sobre-mi"),
    "equipo": ("page", 1135, "mi-equipo"),
    "olga-torres": ("page", 1150, "olga"),
    "elena-llopico": ("page", 1176, "elena"),
    "nerea-rascado": ("page", 1187, "nerea"),
    "blog": ("page", 820, "blog"),
    "servicios": ("page", 663, "servicios"),
    "gracias": ("page", 1480, "gracias"),
    "dependencia-emocional-zaragoza": ("page", 1846, "dependencia-emocional"),
    "terapia-toc-online": ("page", 1617, "toc"),
    "terapia-pareja-zaragoza": ("page", 1434, "terapia-de-pareja-presencial"),
    "terapia-pareja-zaragoza@online": ("page", 1528, "terapia-de-pareja-online"),
    "terapia-individual-zaragoza": ("page", 1706, "terapia-individual-presencial"),
    "terapia-individual-online": ("page", 1345, "terapia-individual"),
    "aviso-legal": ("page", 1060, "aviso-legal-y-condiciones-generales-de-uso"),
    "politica-privacidad": ("page", 1066, "politica-de-privacidad-del-sitio-web"),
    "politica-cookies": ("page", 1067, "politica-de-cookies"),
    "terapia-para-la-ansiedad": ("post", 829, "terapia-para-la-ansiedad"),
    "terapia-online": ("page", None, "terapia-online"),
    "terapia-duelo-zaragoza": ("page", None, "terapia-duelo-zaragoza"),
    "ansiedad-laboral-zaragoza": ("page", None, "ansiedad-laboral-zaragoza"),
    "terapia-emdr-online": ("page", None, "terapia-emdr-online"),
}

def adaptar(txt):
    for viejo, nuevo in SLUGS.items():
        # enlaces relativos ("/x/", "/x/#ancla") y absolutos (…com/x/)
        txt = re.sub(rf'(?<=["\'(\s]|m)/{re.escape(viejo)}/', f"/{nuevo}/", txt)
    txt = txt.replace('"menu": "principal"', '"menu": "menu-principal"')
    return txt

seo = {d["url"].strip("/") or "index": d for d in json.loads((SRC / "_seo.json").read_text())}
for f in sorted(SRC.glob("*.json")):
    if f.name in ("_auditoria.json", "_seo.json", "_fotos.json"): continue
    t = adaptar(f.read_text())
    json.loads(t)
    (OUT / f.name).write_text(t)

mapa = []
for plantilla, (tipo, pid, slug) in MAPA.items():
    base = plantilla.split("@")[0]
    s = seo.get(base, {})
    mapa.append({"plantilla": base, "tipo": tipo, "id": pid, "slug": slug,
                 "titulo_seo": s.get("titulo", ""), "descripcion_seo": s.get("descripcion", "")})
(OUT / "_mapa.json").write_text(json.dumps(mapa, ensure_ascii=False, indent=1))

restos = set(re.findall(r'href=\\"(/[a-z0-9-]+/)', " ".join(p.read_text() for p in OUT.glob("*.json"))))
validos = {f"/{m['slug']}/" for m in mapa if m["slug"]}
print("enlaces internos sin página:", sorted(restos - validos) or "ninguno")
