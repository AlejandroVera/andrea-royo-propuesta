# Plantillas de Elementor · Andrea Royo Psicología

Generadas con `_fuente/elementor.py` a partir de las páginas HTML de la propuesta (si cambias una página, vuelve a ejecutar `python3 _fuente/elementor.py`).

## Cómo importarlas
1. **Fotos:** sube a Medios estas 5 fotos (están en `img/`) **en diciembre de 2026** y con el mismo nombre, para que la ruta sea `/wp-content/uploads/2026/12/<nombre>`:

   - `andrea-royo-psicologa-sanitaria-despacho.jpg`
   - `andrea-royo-psicologa-zaragoza-consulta.jpg`
   - `andrea-royo-terapia-zaragoza.jpg`
   - `consulta-psicologia-coso-zaragoza.jpg`
   - `flores-consulta.jpg`

   Si se suben otro mes, busca y reemplaza `uploads/2026/12/` en los JSON. El logo y las fotos de Olga, Elena y Nerea ya apuntan a su WordPress actual.
2. **Tipografías:** en Elementor → Ajustes del sitio, añade Playfair Display (400, 500, 600), Figtree (400, 500, 600) y Allura. La cabecera también las carga.
3. **Menú:** crea en Apariencia → Menús un menú con el slug `principal`: Servicios (con sus 8 páginas como submenú), Sobre mí, Equipo, Tarifas (`/#tarifas`), Blog, Contacto (`/#contacto`).
4. **Theme Builder:** importa `_cabecera.json` (todo el sitio), `_cabecera-landing.json` (condición: las 9 páginas de servicio) y `_pie.json` (todo el sitio).
5. **Páginas:** crea cada página con el slug de la tabla, importa su JSON (Plantillas → Importar) e insértalo. Plantilla de página: «Elementor Ancho completo».
6. **Formularios:** son el widget Formulario de Elementor Pro: envían a psico.andrearoyo@gmail.com y redirigen a `/gracias/` (ahí va la conversión de Google Ads). Cada formulario lleva su nombre («Contacto · origen») para saber de qué página llega cada solicitud.
7. **Datos para Google:** cada página lleva su schema en un widget HTML al final. Si Rank Math/Yoast también genera LocalBusiness, desactiva uno de los dos para no duplicar.
8. **Título y descripción SEO** de cada página (pegar en Rank Math/Yoast):

| URL | Título | Descripción |
|---|---|---|
| `/andrea-royo/` | Andrea Royo, psicóloga · Trauma, autoestima, pareja y sexología | Andrea Royo Psicología | Andrea Royo Alejandre: Psicóloga General Sanitaria, sexóloga y terapeuta de pareja. Coordinadora del equipo. Terapia individual y de pareja · Online y presenc |
| `/ansiedad-laboral-zaragoza/` | Terapia para la ansiedad laboral en Zaragoza y online | Andrea Royo Psicología | Terapia para la ansiedad laboral en Zaragoza (Coso 98-100) y online: cuando la cabeza sigue en el trabajo al acabar la jornada. Sesiones individuales de 60 minutos por 70 €. |
| `/aviso-legal/` | Aviso legal y condiciones de uso | Andrea Royo Psicología | Aviso legal y condiciones de uso de www.andrearoyopsicologia.com, titularidad de Andrea Royo Alejandre, psicóloga colegiada A-03988. |
| `/blog/` | Blog de psicología | Andrea Royo Psicología · Zaragoza | Artículos de psicología del equipo de Andrea Royo Psicología: ansiedad, relaciones, pareja, duelo y bienestar emocional. |
| `/dependencia-emocional-zaragoza/` | Terapia para la dependencia emocional en Zaragoza | Andrea Royo Psicología | Terapia para la dependencia emocional en Zaragoza (Coso 98-100) y online. Aprende a construir relaciones desde la seguridad, sin perderte a ti misma. Llamada gratuita de 15 minutos. |
| `/elena-llopico/` | Elena Llopico, psicóloga · TOC, fobias, ansiedad y duelo | Andrea Royo Psicología | Elena Llopico: Psicóloga General Sanitaria especializada en TOC y fobias. Terapia individual · Online. |
| `/equipo/` | Nuestro equipo de psicólogas en Zaragoza | Andrea Royo Psicología | Conoce al equipo de Andrea Royo Psicología: cuatro psicólogas sanitarias especializadas en trauma, pareja y sexología, TOC, fobias, duelo y dificultades emocionales. Zaragoza y online. |
| `/gracias/` | Gracias | Andrea Royo Psicología | Hemos recibido tu solicitud. Te llamaremos en menos de 24 horas laborables. |
| `/` | Psicólogo en Zaragoza | Andrea Royo Psicología · Coso 98 | Psicólogas sanitarias en el centro de Zaragoza. Terapia individual y de pareja, presencial y online. Llamada informativa gratuita de 15 minutos. Desde 65 €. |
| `/nerea-rascado/` | Nerea Rascado, psicóloga · Duelo, depresión y dificultades emocionales | Andrea Royo Psicología | Nerea Rascado: Psicóloga General Sanitaria especializada en duelo y dificultades emocionales. Terapia individual · Online y presencial en Zaragoza. |
| `/olga-torres/` | Olga Torres, psicóloga · Sexología, pareja, trauma y EMDR | Andrea Royo Psicología | Olga Torres: Psicóloga especializada en sexología, terapia de pareja y EMDR. Terapia individual y de pareja · Online. |
| `/politica-cookies/` | Política de cookies | Andrea Royo Psicología | Política de cookies de www.andrearoyopsicologia.com, titularidad de Andrea Royo Alejandre, psicóloga colegiada A-03988. |
| `/politica-privacidad/` | Política de privacidad | Andrea Royo Psicología | Política de privacidad de www.andrearoyopsicologia.com, titularidad de Andrea Royo Alejandre, psicóloga colegiada A-03988. |
| `/terapia-duelo-zaragoza/` | Terapia de duelo en Zaragoza y online | Andrea Royo Psicología | Psicólogas con formación en duelo en Zaragoza (Coso 98-100) y online: muerte de un ser querido, duelo perinatal, pérdida de una mascota o una ruptura. Llamada gratuita de 15 minutos. |
| `/terapia-emdr-online/` | Terapia EMDR online para trauma y apego | Andrea Royo Psicología | Terapia EMDR online para trauma y apego con psicólogas formadas en EMDR. Sesiones individuales de 60 minutos por 70 € y también dentro de la terapia de pareja. Llamada gratuita de 15 minutos. |
| `/terapia-individual-online/` | Terapia individual online | Psicólogas sanitarias · Andrea Royo Psicología | Terapia psicológica individual online por videollamada, desde cualquier lugar de España. Sesiones de 60 minutos por 70 € con psicólogas sanitarias especializadas. Llamada gratuita de 15 minutos. |
| `/terapia-individual-zaragoza/` | Terapia individual en Zaragoza | Andrea Royo Psicología · Coso 98 | Terapia psicológica individual presencial en el centro de Zaragoza (Coso 98-100). Sesiones de 60 minutos por 70 €. Psicólogas sanitarias con distintas especialidades. |
| `/terapia-online/` | Terapia psicológica online | Andrea Royo Psicología | Terapia psicológica online en toda España con un equipo de psicólogas sanitarias especializadas. Individual (60 min, 70 €) y de pareja (75 min, 90 €). Llamada gratuita de 15 minutos. |
| `/terapia-para-la-ansiedad/` | Terapia para la ansiedad | Blog de Andrea Royo Psicología | Qué es la ansiedad, por qué aparece, qué la mantiene en el tiempo y cómo se trabaja en terapia, con un pequeño ejercicio para empezar a entenderla. |
| `/terapia-pareja-zaragoza/` | Terapia de pareja en Zaragoza y online | Andrea Royo Psicología | Terapia de pareja y sexología presencial en el Coso (Zaragoza) y online en toda España. Sesiones de 75 minutos por 90 €. Llamada gratuita de 15 minutos para resolver vuestras dudas. |
| `/terapia-toc-online/` | Psicóloga especialista en TOC online | Andrea Royo Psicología | Terapia para el TOC por videollamada con Elena Llopico, psicóloga sanitaria especializada en trastorno obsesivo-compulsivo. Llamada de valoración gratuita de 15 minutos. |

## Auditoría

| Plantilla | Secciones | KB |
|---|---|---|
| andrea-royo.json | 5 | 38.1 |
| ansiedad-laboral-zaragoza.json | 12 | 78.7 |
| aviso-legal.json | 2 | 18.2 |
| blog.json | 4 | 20.8 |
| dependencia-emocional-zaragoza.json | 11 | 72.8 |
| elena-llopico.json | 5 | 38.0 |
| equipo.json | 4 | 26.9 |
| gracias.json | 2 | 6.1 |
| index.json | 14 | 101.1 |
| nerea-rascado.json | 5 | 37.4 |
| olga-torres.json | 5 | 37.6 |
| politica-cookies.json | 2 | 30.6 |
| politica-privacidad.json | 2 | 37.9 |
| terapia-duelo-zaragoza.json | 11 | 74.3 |
| terapia-emdr-online.json | 11 | 72.3 |
| terapia-individual-online.json | 10 | 70.8 |
| terapia-individual-zaragoza.json | 11 | 72.9 |
| terapia-online.json | 11 | 73.3 |
| terapia-para-la-ansiedad.json | 3 | 31.2 |
| terapia-pareja-zaragoza.json | 12 | 84.6 |
| terapia-toc-online.json | 12 | 87.2 |
| _cabecera.json | 1 | 4.8 |
| _cabecera-landing.json | 1 | 4.2 |
| _pie.json | 1 | 12.8 |

Total: 24 plantillas, 157 secciones, 1132.6 KB.

- 0 `data:image` · 0 `rem` · 0 `var(--)` · 0 `display:contents`
- font-size en el HTML embebido: solo `16px`, `24px` y `clamp(32px,4.5vw,48px)`
- Widgets nativos: escala 48/38/30, 24/22/20 o 16/16/15, todos con `_mobile`
- 0 font-size fijos ≥30px · todas las rejillas multicolumna con media query (`.ar-g2` 1 col <820px; `.ar-g3` 2 col 681–1024px y 1 col ≤680px) · todas las clases de @media existen
- Items de grid/flex con texto con `min-width:0` · todas las secciones con `padding_mobile` y `padding_tablet`
- Las filas «icono + texto» (pasos, listas con check, tarjetas de dudas) pasan a flex con icono `flex:none`, para que no se partan en móvil