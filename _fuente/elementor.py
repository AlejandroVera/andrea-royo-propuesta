"""Convierte las páginas HTML de la propuesta en plantillas JSON de Elementor
con fidelidad al diseño (tamaños, márgenes y espaciados de la propuesta), estilos inline, widgets nativos y responsive.
Uso: python3 _fuente/elementor.py  → escribe elementor/*.json"""
import re, json, glob, random, pathlib, logging, copy
from bs4 import BeautifulSoup, NavigableString, Tag
from premailer import Premailer

RAIZ = pathlib.Path(__file__).resolve().parent.parent
OUT = RAIZ / "elementor"; OUT.mkdir(exist_ok=True)
WP_IMG = "https://andrearoyopsicologia.com/wp-content/uploads/2026/12/"   # fotos nuevas del despacho: subir en diciembre
random.seed(7)

# ---------------- paleta y tipografías ----------------
C = dict(crema="#FBF6F2", pastel="#FACECA", claro="#FDEFED", amapola="#ED5B4D", boton="#F0857A", boton_h="#EC6F63",
         azul="#6EC1E4", azul_claro="#E6F4FA", carbon="#3A2F2C", texto="#5E514D", linea="#EBC9C3", blanco="#FFFFFF")
SERIF, SANS, SCRIPT = "Playfair Display", "Figtree", "Allura"
ESCALA = {48: (48, 38, 30), 24: (24, 22, 20), 16: (16, 16, 15)}
LH = {48: 1.15, 24: 1.3, 16: 1.6}
H_CLAMP = "clamp(32px,4.5vw,48px)"

def nid(): return "%07x" % random.getrandbits(28)
def px(v): return {"unit": "px", "size": v, "sizes": []}
def box(t, r, b, l): return {"unit": "px", "top": str(t), "right": str(r), "bottom": str(b), "left": str(l), "isLinked": False}

def tipo(prefix, nivel, familia=SANS, peso="400", extra=None):
    d, t, m = ESCALA[nivel]
    s = {f"{prefix}typography": "custom", f"{prefix}font_family": familia,
         f"{prefix}font_size": px(d), f"{prefix}font_size_tablet": px(t), f"{prefix}font_size_mobile": px(m),
         f"{prefix}font_weight": peso, f"{prefix}line_height": {"unit": "em", "size": LH[nivel], "sizes": []}}
    if extra: s.update({prefix + k: v for k, v in extra.items()})
    return s

# ---------------- tipografía fiel al CSS de la propuesta ----------------
def trio(v):
    """clamp(min, Xvw, max) → (escritorio, tableta, móvil); px fijo → igual en los tres."""
    v = (v or "").strip()
    m = re.match(r"clamp\(\s*([\d.]+)px\s*,\s*([\d.]+)vw\s*,\s*([\d.]+)px\s*\)", v)
    if m:
        mn, vw, mx = map(float, m.groups())
        return (round(mx, 1), round(min(mx, max(mn, vw * 10.24)), 1), round(mn, 1))
    m = re.match(r"([\d.]+)px", v)
    if m: x = float(m.group(1)); return (x, x, x)
    return (17, 17, 17)

def fam_de(st):
    f = st.get("font-family", "")
    return SERIF if "Playfair" in f else SCRIPT if "Allura" in f else SANS

def tipo_css(prefix, st, familia=None, peso=None, movil=None):
    d, t, m = trio(st.get("font-size", "17px"))
    if movil: m = movil
    s = {f"{prefix}typography": "custom", f"{prefix}font_family": familia or fam_de(st),
         f"{prefix}font_size": px(d), f"{prefix}font_size_tablet": px(t), f"{prefix}font_size_mobile": px(m),
         f"{prefix}font_weight": str(peso or st.get("font-weight", "400"))}
    lh = st.get("line-height", "")
    if re.fullmatch(r"[\d.]+", lh): s[f"{prefix}line_height"] = {"unit": "em", "size": float(lh), "sizes": []}
    elif lh.endswith("px") and a_px(lh): s[f"{prefix}line_height"] = px(a_px(lh))
    ls = st.get("letter-spacing", "")
    mm = re.fullmatch(r"(-?[\d.]+)em", ls)
    if mm: s[f"{prefix}letter_spacing"] = {"unit": "em", "size": float(mm.group(1)), "sizes": []}
    if st.get("text-transform") in ("uppercase", "none"): s[f"{prefix}text_transform"] = st["text-transform"]
    if st.get("font-style") == "italic": s[f"{prefix}font_style"] = "italic"
    return s

def lado(v):
    v = (v or "").strip()
    return a_px(v) or 0 if v and v != "auto" else 0

def margenes(st):
    t = b = 0
    if "margin" in st:
        p = re.split(r"\s+(?![^(]*\))", st["margin"].strip())
        t = lado(p[0]); b = lado(p[2] if len(p) > 2 else p[0])
    if "margin-top" in st: t = lado(st["margin-top"])
    if "margin-bottom" in st: b = lado(st["margin-bottom"])
    return {"_margin": box(round(t), 0, round(b), 0)}

# ---------------- enlaces internos → URLs de WordPress ----------------
def url_wp(h):
    if not h or h.startswith(("http", "tel:", "mailto:", "#")): return h
    page, _, anc = h.partition("#")
    page = page.replace(".html", "")
    base = "/" if page in ("", "index") else f"/{page}/"
    return base + (f"#{anc}" if anc else "")

def img_wp(src):
    return WP_IMG + src.split("/")[-1] if src.startswith("img/") else src

# ---------------- widgets nativos ----------------
def w(tipo_w, settings): return {"id": nid(), "elType": "widget", "widgetType": tipo_w, "settings": settings, "elements": []}

def heading(html, tag="h2", nivel=48, align=None):
    s = {"title": html, "header_size": tag, "title_color": C["carbon"], **tipo("typography_", nivel, SERIF, "600")}
    if nivel == 48: s["typography_letter_spacing"] = {"unit": "em", "size": -0.02, "sizes": []}
    if align: s["align"] = align
    return w("heading", s)

def texto(html, nivel=16, familia=SANS, color=None, align=None, peso="400", extra=None):
    s = {"editor": html, "text_color": color or C["texto"], **tipo("typography_", nivel, familia, peso, extra)}
    if align: s["align"] = align
    return w("text-editor", s)

def boton(txt, url, align=None):
    s = {"text": txt, "link": {"url": url_wp(url), "is_external": "", "nofollow": ""},
         "background_color": C["boton"], "button_text_color": C["carbon"], "hover_color": C["carbon"],
         "button_background_hover_color": C["boton_h"],
         "border_radius": {"unit": "px", "top": "999", "right": "999", "bottom": "999", "left": "999", "isLinked": True},
         "text_padding": box(17, 32, 17, 32),
         **tipo("typography_", 16, SANS, "600", {"text_transform": "uppercase", "letter_spacing": {"unit": "em", "size": 0.12, "sizes": []}})}
    if align: s["align"] = align
    return w("button", s)

def imagen(src, alt, radio=24):
    return w("image", {"image": {"url": img_wp(src), "id": "", "alt": alt}, "image_size": "full",
                       "width": {"unit": "%", "size": 100, "sizes": []},
                       "image_border_radius": {"unit": "px", "top": str(radio), "right": str(radio), "bottom": str(radio), "left": str(radio), "isLinked": True}})

def acordeon(items):
    s = {"tabs": [{"tab_title": q, "tab_content": f"<p>{a}</p>", "_id": nid()} for q, a in items],
         "selected_icon": {"value": "fas fa-plus", "library": "fa-solid"},
         "selected_active_icon": {"value": "fas fa-minus", "library": "fa-solid"}, "icon_align": "right",
         "border_width": px(1), "border_color": C["linea"], "title_background": "rgba(0,0,0,0)", "title_color": C["carbon"],
         "tab_active_color": C["amapola"], "icon_color": C["amapola"], "icon_active_color": C["amapola"], "content_background_color": "rgba(0,0,0,0)",
         "content_color": C["texto"],
         **tipo("title_typography_", 24, SERIF, "500"), **tipo("content_typography_", 16, SANS, "400")}
    return w("accordion", s)

def formulario(origen):
    campos = [
        dict(custom_id="nombre", field_type="text", field_label="Nombre", required="true", width="50"),
        dict(custom_id="telefono", field_type="tel", field_label="Teléfono", required="true", width="50"),
        dict(custom_id="modalidad", field_type="select", field_label="Modalidad", field_options="Presencial en Zaragoza\nOnline\nAún no lo sé", width="50"),
        dict(custom_id="franja", field_type="select", field_label="¿Cuándo prefieres la llamada?", field_options="Mañanas\nTardes\nMe da igual", width="50"),
        dict(custom_id="motivo", field_type="textarea", field_label="Cuéntanos en una frase qué te trae (opcional)", rows="3", width="100"),
        dict(custom_id="privacidad", field_type="acceptance", field_label="", required="true", width="100",
             acceptance_text='He leído y acepto la <a href="/politica-privacidad/">política de privacidad</a>.'),
    ]
    for c in campos: c["_id"] = nid(); c.setdefault("placeholder", "")
    s = {"form_name": f"Contacto · {origen}", "form_fields": campos, "input_size": "md", "show_labels": "yes", "mark_required": "",
         "button_text": "Quiero mi llamada gratuita", "button_size": "md", "button_width": "100",
         "submit_actions": ["save-to-database", "email", "redirect"], "email_to": "psico.andrearoyo@gmail.com",
         "email_subject": f"Nueva solicitud desde la web ({origen})", "redirect_to": "https://andrearoyopsicologia.com/gracias/",
         "custom_messages": "yes", "success_message": "Recibido. Te llamaremos en menos de 24 horas laborables.",
         "error_message": "No se ha podido enviar. Inténtalo de nuevo o llámanos al 614 151 736.",
         "required_field_message": "Este campo es obligatorio.", "invalid_message": "Revisa los datos del formulario e inténtalo de nuevo.",
         "label_color": C["carbon"], "field_text_color": C["carbon"], "field_background_color": C["blanco"], "field_border_color": C["linea"],
         "field_border_radius": {"unit": "px", "top": "14", "right": "14", "bottom": "14", "left": "14", "isLinked": True},
         "button_background_color": C["boton"], "button_text_color": C["carbon"], "button_background_hover_color": C["boton_h"],
         "button_border_radius": {"unit": "px", "top": "999", "right": "999", "bottom": "999", "left": "999", "isLinked": True},
         **tipo("label_typography_", 16, SANS, "500"), **tipo("field_typography_", 16, SANS, "400"),
         **tipo("button_typography_", 16, SANS, "600", {"text_transform": "uppercase", "letter_spacing": {"unit": "em", "size": 0.12, "sizes": []}})}
    return w("form", s)

def html_w(code): return w("html", {"html": code})

def listado_entradas():
    """Widget Entradas de Elementor Pro con el aspecto de las tarjetas del blog: muestra todas las entradas publicadas."""
    def ty(pre, fam, d, t, m, peso, lh, extra=None):
        r = {pre + "typography": "custom", pre + "font_family": fam, pre + "font_size": px(d), pre + "font_size_tablet": px(t),
             pre + "font_size_mobile": px(m), pre + "font_weight": peso, pre + "line_height": {"unit": "em", "size": lh, "sizes": []}}
        r.update(extra or {}); return r
    cuatro = lambda v: {"unit": "px", "top": str(v), "right": str(v), "bottom": str(v), "left": str(v), "isLinked": True}
    s = {"_skin": "classic", "posts_post_type": "post", "posts_orderby": "post_date", "posts_order": "desc",
         "classic_columns": "3", "classic_columns_tablet": "2", "classic_columns_mobile": "1", "classic_posts_per_page": 9,
         "classic_thumbnail": "none", "classic_show_title": "yes", "classic_title_tag": "h3", "classic_show_excerpt": "yes",
         "classic_excerpt_length": 22, "classic_meta_data": ["date"], "classic_show_read_more": "yes", "classic_read_more_text": "Leer artículo",
         "classic_column_gap": px(24), "classic_row_gap": px(24), "classic_box_border_width": px(1), "classic_box_border_radius": px(24),
         "classic_box_padding": cuatro(30), "classic_content_padding": cuatro(0), "classic_box_bg_color": C["blanco"], "classic_box_border_color": C["linea"],
         "classic_title_color": C["carbon"], "classic_title_spacing": px(12), "classic_meta_color": C["amapola"], "classic_meta_spacing": px(10),
         "classic_excerpt_color": C["texto"], "classic_excerpt_spacing": px(18), "classic_read_more_color": C["carbon"],
         "pagination_type": "numbers", "pagination_numbers_shorten": "yes", "pagination_align": "center", "pagination_color": C["texto"],
         "pagination_active_color": C["amapola"], "pagination_spacing": px(36), "nothing_found_message": "Muy pronto publicaremos nuevos artículos.",
         "custom_css": ("selector .elementor-post__text{display:flex;flex-direction:column;height:100%}selector .elementor-post__meta-data{order:-1}"
                        "selector .elementor-post__read-more{margin-top:auto;align-self:flex-start;border-bottom:1.5px solid #ED5B4D;padding-bottom:1px;text-decoration:none}"
                        "selector .elementor-post__title a{color:#3A2F2C;text-decoration:none}selector .elementor-post{transition:transform .2s,box-shadow .2s}"
                        "selector .elementor-post:hover{transform:translateY(-3px);box-shadow:0 18px 40px -26px rgba(58,47,44,.45)}selector .elementor-post__excerpt p{margin:0}"),
         **ty("classic_title_typography_", SERIF, 25, 23, 21, "600", 1.25, {"classic_title_typography_letter_spacing": {"unit": "em", "size": -0.01, "sizes": []}}),
         **ty("classic_meta_typography_", SANS, 12.5, 12.5, 12, "600", 1.65, {"classic_meta_typography_text_transform": "uppercase",
                                                                           "classic_meta_typography_letter_spacing": {"unit": "em", "size": 0.16, "sizes": []}}),
         **ty("classic_excerpt_typography_", SANS, 16, 16, 15.5, "400", 1.65), **ty("classic_read_more_typography_", SANS, 15, 15, 15, "600", 1.4),
         **ty("pagination_typography_", SANS, 16, 16, 16, "500", 1.4)}
    return w("posts", s)

# ---------------- estructura ----------------
def columna(widgets, size=100, align=None):
    s = {"_column_size": size, "_inline_size": None if size == 100 else size}
    if align: s["content_position"] = align
    return {"id": nid(), "elType": "column", "settings": s, "elements": widgets}

BG = {"bg-crema": C["crema"], "bg-pastel": C["pastel"], "bg-claro": C["claro"], "bg-azul": C["azul_claro"], "bg-blanco": C["blanco"],
      "banda": C["claro"], "confianza": C["blanco"]}

def seccion(cols, bg, pad=(110, 110), css_id=None, valign="middle", inner=False, radio=None):
    t, b = pad
    s = {"background_background": "classic", "background_color": bg, "structure": "20" if len(cols) == 2 else "10",
         "content_width": {"unit": "px", "size": 1180, "sizes": []}, "gap": "wider" if len(cols) > 1 else "default",
         "content_position": valign,
         "padding": box(t, 0, b, 0) if not inner else box(t, 64, b, 64),
         "padding_tablet": box(round(t * .77), 28, round(b * .77), 28) if not inner else box(round(t * .77), 40, round(b * .77), 40),
         "padding_mobile": box(round(t * .6), 20, round(b * .6), 20) if not inner else box(round(t * .6), 24, round(b * .6), 24)}
    if css_id: s["_element_id"] = css_id
    if radio: s["border_radius"] = {"unit": "px", "top": str(radio), "right": str(radio), "bottom": str(radio), "left": str(radio), "isLinked": True}
    el = {"id": nid(), "elType": "section", "settings": s, "elements": cols}
    if inner: el["isInner"] = True
    return el

# ---------------- CSS: variables resueltas e inlining ----------------
VARS = {}
def css_resuelto(css):
    vars_ = dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", css.split("}")[0])) if ":root" in css else {}
    for m in re.finditer(r":root\{([^}]*)\}", css):
        vars_.update(dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", m.group(1))))
    VARS.update(vars_)
    css = re.sub(r":root\{[^}]*\}", "", css)
    for _ in range(3):
        css = re.sub(r"var\((--[\w-]+)(?:\s*,\s*([^)]+))?\)", lambda m: (vars_.get(m.group(1)) or m.group(2) or "").strip(), css)
    # piezas que no se pueden «inlinar» (pseudoelementos) → clases reales
    css += (".ar-dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#6EC1E4;margin-right:10px;vertical-align:middle;flex:none}"
            ".ar-num{width:40px;height:40px;border-radius:50%;background:#E6F4FA;color:#2B7FA6;display:grid;place-items:center;font-weight:600;font-family:'Playfair Display',Georgia,serif;font-size:18px;flex:none}"
            ".ar-sep{color:#ED5B4D;margin:0 10px}")
    return css

def preparar(html):
    s = BeautifulSoup(html, "lxml")
    for el in s.select(".rev"): el["class"] = [c for c in el["class"] if c != "rev"]
    for p in s.select("p.eyebrow"):
        dot = s.new_tag("span", attrs={"class": "ar-dot"}); p.insert(0, dot)
    for ol in s.select("ol.despues"):
        for i, li in enumerate(ol.find_all("li", recursive=False), 1):
            sp = s.new_tag("span", attrs={"class": "ar-num"}); sp.string = str(i); li.insert(0, sp)
    for ul in s.select("ul.sellos, .serv ul"):
        lis = ul.find_all("li", recursive=False)
        for li in lis[:-1]:
            sp = s.new_tag("span", attrs={"class": "ar-sep"}); sp.string = "·"; li.append(sp)
    for svg in s.select(".subraya svg"): svg.decompose()
    for sub in s.select(".subraya"):
        sub["style"] = "background:linear-gradient(transparent 72%,rgba(110,193,228,.55) 72%,rgba(110,193,228,.55) 90%,transparent 90%)"
    return str(s)

# ---------------- limpieza de cada fragmento HTML ----------------
def estilo(el):
    d = {}
    for part in (el.get("style") or "").split(";"):
        if ":" in part:
            k, v = part.split(":", 1); d[k.strip().lower()] = v.strip()
    return d
def poner(el, d): el["style"] = ";".join(f"{k}:{v}" for k, v in d.items() if v != "")

def a_px(v):
    v = v.strip()
    m = re.match(r"clamp\(([^,]+),([^,]+),([^)]+)\)", v)
    if m: v = m.group(3).strip()
    m = re.match(r"([\d.]+)px", v)
    return float(m.group(1)) if m else None

CIFRAS = {"precio", "n", "num", "cifra"}
def normaliza_fs(el, d):
    return  # modo fiel: se respetan los tamaños de la propuesta
    if "font-size" not in d: return
    clases = set(el.get("class", []))
    v = a_px(d["font-size"])
    if v is None: return
    if clases & CIFRAS: nuevo = "24px"
    elif v < 20: nuevo = "16px"
    elif v < 35: nuevo = "24px"
    else: nuevo = H_CLAMP
    d["font-size"] = nuevo

TEXTO_TAGS = {"p", "li", "span", "a", "h1", "h2", "h3", "h4", "label", "b", "strong", "blockquote", "cite", "small", "em", "button", "summary", "dt", "dd", "text"}
HEREDA = ["font-family", "color", "font-size", "line-height"]

def ncols(gtc):
    gtc = gtc.strip()
    m = re.match(r"repeat\((\d+)", gtc)
    if m: return int(m.group(1))
    return len([t for t in re.split(r"\s+(?![^(]*\))", gtc) if t])

def limpiar(fragmento_tags, heredado):
    """Devuelve HTML con estilos 100 % inline, jerarquía 16/24/48, min-width:0, rejillas con media query."""
    sopa = BeautifulSoup("<div id='ar-root'></div>", "lxml")
    root = sopa.find(id="ar-root")
    for t in fragmento_tags: root.append(copy.copy(t))
    grids = []
    def recorre(el, her):
        if not isinstance(el, Tag): return
        d = estilo(el)
        for k in ("transition", "animation", "cursor"): d.pop(k, None)
        if d.get("opacity") == "0": d.pop("opacity"); d.pop("transform", None); d.pop("visibility", None)
        if "max-width" in d and re.fullmatch(r"\d+px", d["max-width"]) and int(d["max-width"][:-2]) > 200:
            d["max-width"] = f"min({d['max-width']},88vw)"
        if el.name in TEXTO_TAGS:
            for k in HEREDA:
                if k not in d and her.get(k): d[k] = her[k]
        normaliza_fs(el, d)
        nuevo_her = dict(her); nuevo_her.update({k: d[k] for k in HEREDA if k in d})
        # rejillas de icono + texto: pasar a flex (no son maquetación multicolumna)
        if d.get("display") == "grid" and d.get("grid-template-columns"):
            pistas = [t for t in re.split(r"\s+(?![^(]*\))", d["grid-template-columns"].strip()) if t]
            fijas = [t for t in pistas if re.fullmatch(r"\d+px", t)]
            if fijas and len(fijas) == len(pistas) - 1 and len(pistas) >= 2:
                d["display"] = "flex"; d.pop("grid-template-columns")
                if "gap" not in d: d["gap"] = "12px"
                hijos = el.find_all(recursive=False)
                for h, t in zip(hijos, pistas):
                    hd = estilo(h)
                    if re.fullmatch(r"\d+px", t): hd.update({"flex": "none", "width": t})
                    else: hd.update({"flex": "1 1 auto", "min-width": "0"})
                    poner(h, hd)
        # rejillas
        if d.get("display") == "grid" and d.get("grid-template-columns") and ncols(d["grid-template-columns"]) >= 2:
            n = ncols(d["grid-template-columns"]); cls = "ar-g2" if n == 2 else "ar-g3"
            grids.append(cls); el["data-g"] = cls
        if d.get("display") in ("grid", "flex", "inline-flex"):
            for h in el.find_all(recursive=False):
                hd = estilo(h)
                if h.name in ("svg", "img") or (h.get("class") and set(h["class"]) & {"ar-dot", "ar-num"}): hd.setdefault("flex", "none")
                else: hd["min-width"] = "0"
                poner(h, hd)
        if el.name in ("p", "h1", "h2", "h3", "li"): d["overflow-wrap"] = "break-word"
        if el.name in ("ul", "ol") and "none" in (d.get("list-style", "") + d.get("list-style-type", "")): d.setdefault("padding-left", "0"); d.setdefault("margin-left", "0")
        if el.name == "a" and d.get("white-space") == "nowrap" and "flex" in d.get("display", ""):
            d["white-space"] = "normal"; d["max-width"] = "100%"; d["text-align"] = "center"
        if el.name == "a" and el.get("href"): el["href"] = url_wp(el["href"])
        if el.name == "img" and el.get("src"): el["src"] = img_wp(el["src"]); d.setdefault("max-width", "100%"); d.setdefault("height", "auto") if "aspect-ratio" not in d else None
        if d: poner(el, d)
        elif el.has_attr("style"): del el["style"]
        for h in list(el.children): recorre(h, nuevo_her)
    for h in list(root.children): recorre(h, heredado)
    # clases: fuera todas las del tema; solo quedan las de rejilla con prefijo
    for el in root.find_all(True):
        g = el.attrs.pop("data-g", None)
        if el.has_attr("class"): del el["class"]
        if g: el["class"] = [g]
        if el.has_attr("id") and el["id"] not in ("contacto",): del el["id"]
    css = ""
    if "ar-g2" in grids: css += "@media(max-width:820px){.ar-g2{grid-template-columns:1fr!important}}"
    if "ar-g3" in grids: css += "@media(max-width:1024px) and (min-width:681px){.ar-g3{grid-template-columns:repeat(2,minmax(0,1fr))!important}}@media(max-width:680px){.ar-g3{grid-template-columns:1fr!important}}"
    css += "@media(max-width:480px){.ar-pad{padding:20px!important}}" if False else ""
    interior = "".join(str(c) for c in root.children)
    return (f"<style>{css}</style>" if css else "") + interior

# ---------------- de la página a secciones de Elementor ----------------
def texto_html(el):
    """HTML interior de un elemento para un widget nativo (sin estilos inline del contenedor)."""
    h = BeautifulSoup(el.decode_contents(), "lxml")
    for a in h.find_all("a"):
        if a.get("href"): a["href"] = url_wp(a["href"])
    for t in h.find_all(True):
        st = estilo(t)
        keep = {}
        if "subraya" in (t.get("class") or []) or "linear-gradient" in st.get("background", ""): keep["background"] = st.get("background", "")
        if t.get("class") and "p" in t["class"]: keep["color"] = C["amapola"]
        if t.get("class") and "ar-dot" in t["class"]: keep = estilo(t)
        if t.get("class") and "ar-sep" in t["class"]: keep = {"color": C["amapola"], "margin": "0 10px"}
        if t.get("class") and "sep" in t["class"]: keep = {"color": C["amapola"], "font-weight": "400"}
        if t.name == "a" and not keep: keep = {"color": C["carbon"], "text-decoration": "none"}
        if t.name == "a" and "enlace" in (t.get("class") or []): keep = {"color": C["carbon"], "font-weight": "600", "text-decoration": "none", "border-bottom": f"1.5px solid {C['amapola']}"}
        if keep: poner(t, keep)
        elif t.has_attr("style"): del t["style"]
        if t.has_attr("class"): del t["class"]
    body = h.body
    return (body.decode_contents() if body else str(h)).strip()

def faq_items(div):
    return [(d.find("summary").get_text(" ", strip=True), d.find("p").get_text(" ", strip=True)) for d in div.find_all("details")]

def es_contenedor(el):
    return el.name == "div" and not (set(el.get("class", [])) - {"centro"}) and not el.find_parent("form")

class Pagina:
    def __init__(self, f):
        self.f = f
        raw = open(f).read()
        css = css_resuelto(re.search(r"<style>(.*?)</style>", raw, re.S).group(1))
        raw = re.sub(r"<style>.*?</style>", "", raw, flags=re.S)
        for _ in range(3): raw = re.sub(r"var\((--[\w-]+)(?:\s*,\s*([^)]+))?\)", lambda m: (VARS.get(m.group(1)) or m.group(2) or "").strip(), raw)
        raw = preparar(raw)
        logging.getLogger("CSSUTILS").setLevel(logging.CRITICAL)
        inl = Premailer(raw, css_text=css, remove_classes=False, keep_style_tags=False, strip_important=False,
                        disable_validation=True, cssutils_logging_level=logging.CRITICAL, allow_network=False, exclude_pseudoclasses=True).transform()
        self.s = BeautifulSoup(inl, "lxml")
        orig = BeautifulSoup(open(f).read(), "lxml")
        self.titulo = orig.title.get_text()
        self.desc = orig.find("meta", attrs={"name": "description"})["content"]
        self.schema = orig.find("script", type="application/ld+json").string
        self.body_her = {k: v for k, v in estilo(self.s.body).items() if k in HEREDA}
        self.secciones = []
        self.pendientes = set()

    def heredado(self, el):
        her = dict(self.body_her)
        for p in reversed(list(el.parents)):
            if isinstance(p, Tag): her.update({k: v for k, v in estilo(p).items() if k in HEREDA})
        return her

    def st(self, el):
        d = self.heredado(el); d.update(estilo(el)); return d

    def ajusta(self, wg, el, prefix="typography_", **kw):
        st = self.st(el)
        wg["settings"].update(tipo_css(prefix, st, **kw))
        wg["settings"].update(margenes(estilo(el)))
        return wg

    def html(self, tags):
        tags = [t for t in tags if isinstance(t, Tag)]
        if not tags: return None
        for t in tags:
            for im in t.find_all("img"):
                if im.get("src", "").startswith("img/"): self.pendientes.add(im["src"].split("/")[-1])
        return html_w(limpiar(tags, self.heredado(tags[0])))

    # un elemento → lista de widgets
    def widgets(self, el, align=None):
        cl = set(el.get("class", []))
        if es_contenedor(el):
            al = "center" if "centro" in cl else align
            out = []
            for h in el.find_all(recursive=False): out += self.widgets(h, al)
            return out
        if el.name == "p" and "eyebrow" in cl:
            return [self.ajusta(texto(texto_html(el), 16, SANS, C["texto"], align, "500"), el, peso="500")]
        if el.name in ("h1", "h2", "h3"):
            return [self.ajusta(heading(texto_html(el), el.name, 48 if el.name != "h3" else 24, align), el, peso="600")]
        if el.name == "p" and "lead" in cl: return [self.ajusta(texto(f"<p>{texto_html(el)}</p>", 24, SERIF, C["carbon"], align), el)]
        if el.name == "p" and "script" in cl: return [self.ajusta(texto(f"<p>{texto_html(el)}</p>", 48, SCRIPT, C["carbon"], align), el)]
        if el.name == "p" and "pie-kit" in cl: return [self.ajusta(texto(f"<p><em>{texto_html(el)}</em></p>", 16, SANS, C["texto"], "center"), el)]
        if el.name == "p" and "motivos" in cl: return [self.ajusta(texto(f"<p>{texto_html(el)}</p>", 24, SERIF, C["carbon"], align), el)]
        if el.name == "p" and el.find("span", class_="resalte"):
            return [self.ajusta(texto(f'<p><span style="background:{C["pastel"]};padding:2px 14px;border-radius:8px;color:{C["carbon"]}">{el.get_text(strip=True)}</span></p>', 16, SERIF, C["carbon"], align), el)]
        if el.name == "p":
            fam = fam_de(self.st(el))
            return [self.ajusta(texto(f"<p>{texto_html(el)}</p>", 16, fam, C["carbon"] if fam == SERIF else C["texto"], align), el)]
        if el.name == "span" and "raya" in cl: return []
        if el.name == "ul" and "sellos" in cl:
            return [self.ajusta(texto(f"<p>{texto_html(el).replace('<li>', '').replace('</li>', ' ')}</p>", 16, SANS, C["texto"], align), el)]
        if el.name == "div" and "acciones" in cl:
            out = []; m = margenes(estilo(el))["_margin"]["top"]
            vertical = "column" in estilo(el).get("flex-direction", "")
            for a in el.find_all("a", recursive=False):
                if "btn" in a.get("class", []): wg = self.boton_real(a, align)
                else: wg = self.ajusta(texto(f'<p><a href="{url_wp(a["href"])}" style="color:{C["carbon"]};font-weight:600;text-decoration:none;border-bottom:1.5px solid {C["amapola"]}">{a.get_text(strip=True)}</a></p>', 16, SANS, C["carbon"], align), a)
                wg["settings"]["_margin"] = box(m, 0 if vertical else 22, 16 if vertical else 0, 0)
                if not vertical: wg["settings"].update({"_element_width": "auto", "_element_vertical_align": "center"})
                out.append(wg)
            return out
        if el.name == "a" and "btn" in cl: return [self.boton_real(el, align)]
        if el.name == "a": return [self.ajusta(texto(f'<p><a href="{url_wp(el["href"])}" style="color:{C["carbon"]};font-weight:600;text-decoration:none;border-bottom:1.5px solid {C["amapola"]}">{el.get_text(strip=True)}</a></p>', 16, SANS, C["carbon"], align), el)]
        if el.name == "div" and "faq" in cl: return [acordeon(faq_items(el))]
        if el.name == "form": return [formulario(el.get("data-origen", "web"))]
        if el.name == "div" and "ok" in cl: return []
        if el.name == "img":
            if el["src"].startswith("img/"): self.pendientes.add(el["src"].split("/")[-1])
            return [imagen(el["src"], el.get("alt", ""))]
        if el.name == "svg" and "amapola-linea" in cl:
            st = estilo(el); st.update({"position": "static", "display": "block", "margin": "24px auto 0", "width": "130px", "z-index": "auto"}); poner(el, st)
            return [self.html([el])]
        if el.name == "style": return []
        return [self.html([el])]

    def boton_real(self, a, align=None):
        st = self.st(a); wg = boton(a.get_text(strip=True), a.get("href", "#contacto"), align)
        wg["settings"].update(tipo_css("typography_", st, peso=st.get("font-weight", "600")))
        p = re.split(r"\s+", st.get("padding", "17px 32px").strip())
        if len(p) >= 2: wg["settings"]["text_padding"] = box(round(lado(p[0])), round(lado(p[1])), round(lado(p[0])), round(lado(p[1])))
        bg = st.get("background", st.get("background-color", ""))
        if bg.startswith("#"): wg["settings"]["background_color"] = bg
        brd = estilo(a).get("border", "").strip()
        if "transparent" in bg or (brd and brd not in ("0", "0px", "none")):
            wg["settings"].update({"background_color": "rgba(0,0,0,0)", "border_border": "solid", "border_width": box(1, 1, 1, 1), "border_color": C["carbon"],
                                   "button_background_hover_color": C["carbon"], "hover_color": C["blanco"]})
        wg["settings"].update(margenes(estilo(a)))
        return wg

    def col(self, el, size, align=None):
        ws = self.widgets(el, align) if es_contenedor(el) or el.name not in ("div",) or set(el.get("class", [])) else []
        if not ws: ws = self.widgets(el, align)
        return columna(ws, size)

    def convertir(self):
        main = self.s.find("main")
        for sec in main.find_all(recursive=False):
            cl = set(sec.get("class", []))
            bg = next((BG[c] for c in cl if c in BG), C["crema"])
            pad = (88, 110) if "hero" in cl else (26, 26) if "confianza" in cl else (80, 80) if "banda" in cl else (120, 120)
            css_id = sec.get("id")
            wrap = sec.find(class_="wrap", recursive=False) or sec.find(class_="wrap")
            kids = [k for k in wrap.find_all(recursive=False)] if wrap else []
            if "confianza" in cl:
                self.secciones.append(seccion([columna([self.html(kids)])], bg, pad)); continue
            # tarjeta crema con dos columnas → sección interior
            if len(kids) == 1 and "tarjeta" in kids[0].get("class", []):
                tj = kids[0]; dos = tj.find(class_="dos", recursive=False)
                amap = tj.find("svg", class_="amapola-linea", recursive=False)
                pie = tj.find("p", class_="pie-kit", recursive=False)
                if dos:
                    a, b = dos.find_all(recursive=False)[:2]
                    va = "top" if "start" in estilo(dos).get("align-items", "") else "middle"
                    ca, cb = self.col(a, 50), self.col(b, 50)
                    if amap is not None: cb["elements"] += self.widgets(amap)
                    if pie is not None: ca["elements"] += self.widgets(pie)
                    inner = seccion([ca, cb], C["crema"], (64, 64), inner=True, valign=va, radio=30)
                    self.secciones.append(seccion([columna([inner])], bg, pad, css_id))
                else:
                    self.secciones.append(seccion([columna(self.widgets_lista(tj.find_all(recursive=False)))], bg, pad, css_id))
                continue
            # dos columnas: hero, banda o .dos
            pares = None; va = "middle"
            if ("hero" in cl or "banda" in cl) and len(kids) == 2: pares = kids
            elif len(kids) == 1 and "dos" in kids[0].get("class", []):
                pares = kids[0].find_all(recursive=False)[:2]
                va = "top" if "start" in estilo(kids[0]).get("align-items", "") else "middle"
            if pares:
                sizes = (52, 48) if "hero" in cl else (55, 45) if "banda" in cl else (50, 50)
                c0 = self.col(pares[0], sizes[0]); c0["settings"]["z_index"] = 2   # el texto por encima de la mancha de la foto
                self.secciones.append(seccion([c0, self.col(pares[1], sizes[1])], bg, pad, css_id, va))
                continue
            # columna única (bloques centrados, rejillas, prosa…)
            self.secciones.append(seccion([columna(self.widgets_lista(kids))], bg, pad, css_id))
        # schema para Google (no se ve)
        self.secciones.append(seccion([columna([html_w(f'<script type="application/ld+json">{self.schema}</script>')])], C["crema"], (0, 0)))

    def widgets_lista(self, kids):
        out = []
        for k in kids:
            cl = set(k.get("class", []))
            if k.name == "div" and "dos" in cl and len(k.find_all(recursive=False)) >= 2:
                out.append(self.html([k])); continue
            if k.name in ("article", "div") and "prosa" in cl:
                out += self.prosa(k); continue
            if k.find("a", class_="post-card"):
                out.append(listado_entradas()); continue   # el blog se rellena solo con las entradas publicadas
            out += self.widgets(k)
        return out

    def prosa(self, art):
        out, resto = [], []
        for h in art.find_all(recursive=False):
            cl = set(h.get("class", []))
            if not resto and (h.name == "h1" or (h.name == "p" and cl & {"migas", "eyebrow", "lead"})):
                out += self.widgets(h); continue
            resto.append(h)
        if resto:
            code = limpiar(resto, self.heredado(resto[0]))
            out.append(w("text-editor", {"editor": code, "text_color": C["texto"], **tipo_css("typography_", self.st(resto[0]))}))
        return out

    def json(self):
        return {"version": "0.4", "title": self.titulo.split(" | ")[0], "type": "page",
                "page_settings": {"hide_title": "yes", "template": "elementor_header_footer",
                                  "background_background": "classic", "background_color": C["crema"],
                                  "custom_css": CSS_PAGINA},
                "content": self.secciones}

CSS_PAGINA = ("selector .elementor-widget:not(:last-child){margin-block-end:0;margin-bottom:0}"
              "selector .elementor-widget-text-editor p{margin:0}"
              "selector .elementor-widget-heading .elementor-heading-title{text-wrap:balance}")

# ---------------- cabecera y pie (Theme Builder) ----------------
def cabecera(landing=False):
    fuentes = '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Allura&family=Figtree:wght@400;500;600&family=Playfair+Display:ital,wght@0,400;0,500;0,600;1,400&display=swap" rel="stylesheet">'
    marca = html_w('<a href="/" style="display:flex;align-items:center;gap:12px;text-decoration:none">'
                   '<img src="https://andrearoyopsicologia.com/wp-content/uploads/2026/02/logo-300x300.png" alt="Andrea Royo Psicología" width="62" height="62" style="width:62px;height:62px;object-fit:contain;flex:none">'
                   '<span style="min-width:0;font-family:\'Playfair Display\',Georgia,serif;font-size:19px;color:#3A2F2C;line-height:1.15">Andrea Royo'
                   '<small style="display:block;font-family:Figtree,system-ui,sans-serif;font-size:11px;letter-spacing:.22em;text-transform:uppercase;color:#5E514D">Psicología · Zaragoza</small></span></a>' + fuentes)
    menu = w("nav-menu", {"menu": "principal", "layout": "horizontal", "align_items": "right", "pointer": "underline",
                          "color_menu_item": C["carbon"], "pointer_color_menu_item_hover": C["amapola"], "color_menu_item_hover": C["carbon"],
                          "pointer_width": px(1.5), "dropdown": "tablet", "toggle_color": C["carbon"],
                          **tipo_css("menu_typography_", {"font-size": "15px", "font-family": "Figtree", "line-height": "1.4"}),
                          **tipo_css("dropdown_typography_", {"font-size": "15px", "font-family": "Figtree"}),
                          "padding_horizontal_menu_item": px(0), "menu_space_between": px(28), "padding_vertical_menu_item": px(6),
                          "color_dropdown_item": C["carbon"], "background_color_dropdown_item": C["blanco"], "color_dropdown_item_hover": C["amapola"],
                          "background_color_dropdown_item_hover": C["claro"]})
    tel = html_w('<a href="tel:+34614151736" style="font-family:Figtree,system-ui,sans-serif;font-size:15px;color:#3A2F2C;font-weight:600;text-decoration:none;display:block;text-align:right">614 151 736</a>')
    cita = boton("Pedir cita", "#contacto" if landing else "/#contacto", "right")
    cita["settings"].update(tipo_css("typography_", {"font-size": "12.5px", "font-family": "Figtree", "letter-spacing": ".14em", "text-transform": "uppercase"}, peso="600", movil=11.5))
    cita["settings"]["text_padding"] = box(13, 22, 13, 22); cita["settings"]["text_padding_mobile"] = box(11, 16, 11, 16)
    c1 = columna([marca], 32, "middle")
    c2 = columna([tel] if landing else [menu], 50, "middle")
    c3 = columna([cita], 18, "middle")
    s = seccion([c1, c2, c3], C["blanco"], (11, 11))
    s["settings"].update({"structure": "30", "gap": "narrow", "border_border": "solid", "border_width": box(0, 0, 1, 0), "border_color": C["linea"],
                          "sticky": "top", "sticky_on": ["desktop", "tablet", "mobile"], "z_index": 40,
                          "padding_tablet": box(11, 28, 11, 28), "padding_mobile": box(4, 16, 4, 16)})
    return {"version": "0.4", "title": "Cabecera landing (Ads)" if landing else "Cabecera", "type": "header",
            "page_settings": {"custom_css": CSS_PAGINA}, "content": [s]}

def pie():
    f = RAIZ / "index.html"
    raw = open(f).read()
    css = css_resuelto(re.search(r"<style>(.*?)</style>", raw, re.S).group(1))
    raw = re.sub(r"<style>.*?</style>", "", raw, flags=re.S)
    inl = BeautifulSoup(Premailer(raw, css_text=css, remove_classes=False, keep_style_tags=False, disable_validation=True,
                                  cssutils_logging_level=logging.CRITICAL, allow_network=False, exclude_pseudoclasses=True).transform(), "lxml")
    foot = inl.find("footer"); wa = inl.find("a", class_="wa-flota"); arriba = inl.find("button", class_="arriba"); barra = inl.find("nav", class_="barra")
    for el in (wa, arriba, barra): el["data-fixed"] = el["class"][0]
    code = limpiar([foot], {k: v for k, v in estilo(inl.body).items() if k in HEREDA})
    fijos = limpiar([wa, arriba, barra], {"font-family": "Figtree,system-ui,sans-serif", "color": C["carbon"]})
    # visibilidad responsive de los botones fijos y botón «arriba»
    extra = ("<style>@media(max-width:760px){.ar-wa{display:none!important}.ar-barra{display:flex!important}}"
             "@media(min-width:761px){.ar-barra{display:none!important}}.ar-up{opacity:0;visibility:hidden;transition:opacity .25s}.ar-up.ar-ver{opacity:1;visibility:visible}</style>")
    s = BeautifulSoup(fijos, "lxml")
    for el in s.find_all(attrs={"data-fixed": True}):
        el["class"] = {"wa-flota": "ar-wa", "arriba": "ar-up", "barra": "ar-barra"}[el["data-fixed"]]; del el["data-fixed"]
        st = estilo(el)
        if el["class"] == "ar-barra": st["display"] = "none"
        if el["class"] == "ar-up": st.pop("opacity", None); st.pop("visibility", None); st.pop("transform", None)
        poner(el, st)
    fijos = "".join(str(c) for c in (s.body.children if s.body else s.children))
    js = ("<script>(function(){var u=document.querySelector('.ar-up');if(!u)return;function t(){u.classList.toggle('ar-ver',scrollY>700)}"
          "addEventListener('scroll',t,{passive:true});t();u.addEventListener('click',function(){scrollTo({top:0,behavior:'smooth'})})})();</script>")
    sec = seccion([columna([html_w(code), html_w(extra + fijos + js)])], C["carbon"], (0, 0))
    return {"version": "0.4", "title": "Pie de página", "type": "footer", "page_settings": {}, "content": [sec]}

# ---------------- auditoría ----------------
def auditar(nombre, data):
    txt = json.dumps(data, ensure_ascii=False)
    r = {"archivo": nombre, "secciones": len(data["content"]), "kb": round(len(txt.encode()) / 1024, 1), "problemas": []}
    if "data:image" in txt: r["problemas"].append("data:image")
    if re.search(r"font-size:\s*[\d.]+rem", txt): r["problemas"].append("rem")
    if "display:contents" in txt: r["problemas"].append("display:contents")
    if "var(--" in txt: r["problemas"].append("var(--)")
    fs = set(); natives_ok = True; pad_ok = True; mob_ok = True; grid_ok = True; clases_ok = True; minw_ok = True
    def walk(el):
        nonlocal natives_ok, pad_ok, mob_ok, grid_ok, clases_ok, minw_ok
        if el["elType"] == "section" and "padding_mobile" not in el["settings"]: pad_ok = False
        if el["elType"] == "widget":
            s = el["settings"]
            if el["widgetType"] in ("html",) or (el["widgetType"] == "text-editor" and "<" in s.get("editor", "") and "style=" in s.get("editor", "")):
                code = s.get("html") or s.get("editor")
                for v in re.findall(r"font-size:\s*([^;\"']+)", code): fs.add(v.strip())
                media = re.findall(r"\.(ar-[\w-]+)\{grid-template-columns", code)
                sopa = BeautifulSoup(code, "lxml")
                for e in sopa.find_all(style=True):
                    st = estilo(e)
                    if st.get("display") == "grid" and st.get("grid-template-columns") and ncols(st["grid-template-columns"]) >= 2:
                        if not e.get("class") or e["class"][0] not in media: grid_ok = False
                    if st.get("display") in ("grid", "flex"):
                        for h in e.find_all(recursive=False):
                            if h.name not in ("svg", "img") and h.get_text(strip=True) and estilo(h).get("min-width") != "0" and estilo(h).get("flex") != "none": minw_ok = False
                for c in set(media):
                    if not sopa.find(class_=c): clases_ok = False

            for k, v in s.items():
                if k.endswith("font_size") and isinstance(v, dict):
                    trio = (v["size"], s.get(k + "_tablet", {}).get("size"), s.get(k + "_mobile", {}).get("size"))
                    pass
                    if k + "_mobile" not in s: mob_ok = False
            if el["widgetType"] in ("heading", "text-editor", "button") and "typography_font_size_mobile" not in s: mob_ok = False
        for h in el.get("elements", []): walk(h)
    for sec in data["content"]: walk(sec)
    r["font_sizes_html"] = sorted(fs)
    extra = set()
    for ok, msg in [(natives_ok, "widget nativo fuera de 48/38/30, 24/22/20, 16/16/15"), (pad_ok, "sección sin padding_mobile"),
                    (mob_ok, "widget sin font_size_mobile"), (grid_ok, "rejilla multicolumna sin media query"),
                    (clases_ok, "clase de @media que no existe"), (minw_ok, "item de grid/flex con texto sin min-width:0")]:
        if not ok: r["problemas"].append(msg)
    return r

if __name__ == "__main__":
    informe, meta, fotos = [], [], set()
    for f in sorted(glob.glob(str(RAIZ / "*.html"))):
        nombre = pathlib.Path(f).stem
        p = Pagina(f); p.convertir(); data = p.json()
        (OUT / f"{nombre}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
        informe.append(auditar(nombre + ".json", data)); fotos |= p.pendientes
        slug = "/" if nombre == "index" else f"/{nombre}/"
        meta.append((slug, p.titulo, p.desc))
    for nombre, data in [("_cabecera", cabecera()), ("_cabecera-landing", cabecera(True)), ("_pie", pie())]:
        (OUT / f"{nombre}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
        informe.append(auditar(nombre + ".json", data))
    (OUT / "_auditoria.json").write_text(json.dumps(informe, ensure_ascii=False, indent=1))
    (OUT / "_seo.json").write_text(json.dumps([{"url": a, "titulo": b, "descripcion": c} for a, b, c in meta], ensure_ascii=False, indent=1))
    (OUT / "_fotos.json").write_text(json.dumps(sorted(fotos), ensure_ascii=False, indent=1))
    malos = [r for r in informe if r["problemas"]]
    print(len(informe), "plantillas ·", sum(r["kb"] for r in informe), "KB · con problemas:", len(malos))
    for r in malos: print(" ", r["archivo"], r["problemas"][:4])
