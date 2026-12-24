# DESIGN.md · Registro MiCA

> Describe el diseño real publicado (v3) en `site/assets/app.css`, `site/assets/app.js` y el HTML generado por `scripts/build_site.py`. Cualquier cambio de diseño necesita aprobación del propietario.

## Principio: la respuesta en 3 segundos
Quien llega quiere saber una sola cosa: ¿puede operar este exchange en España? La jerarquía de cada página de marca o ficha lo resuelve en este orden:
1. **Cabecera** (`.phead.card`): logotipo, antetítulo con la fecha del registro («registro ESMA a dd/mm/aaaa») y `<h1>` con la pregunta («¿Está Bitget autorizado en España?»).
2. **Pastillas** (`.pills`): estado en España y tipo de autorización.
3. **Veredicto** (`.verdict`): una frase clara y una explicación corta.
4. Después, el detalle: sociedades, ficha editorial, «En resumen», datos (`.facts`, `.kv`), preguntas frecuentes y fuentes.

En la portada: titular «¿Tu exchange está autorizado en España?», buscador grande con sugerencias, atajos de marcas populares y las cuatro cifras (`.stats`: pueden operar en España, activos UE/EEE, Art. 59, Art. 60).

## Color y estados
Tokens en `:root` de `app.css`:
- Fondo y texto: `--bg #f6f8fb`, `--card #fff`, `--tx #0a1220`, `--tx2 #475467`, `--tx3 #5d6a7e`; acento verde `--acc #059669` / `--acc2 #047857`.
- Estados: `--ok` verde, `--no` rojo, `--ntf` ámbar, `--lic` azul, `--unk` gris, cada uno con fondo (`…bg`) y borde (`…ln`).
- Radios `--r 18px` / `--r2 12px`; tipografía Inter variable, alojada en el propio sitio.

Pastillas (`.pill`):
| Clase | Uso | Aspecto |
|---|---|---|
| `.ok` | «Puede operar en España» | verde |
| `.no` | «España no notificada», «Autorización retirada», «No figura en el registro MiCA» | rojo |
| `.pend` | «Autorizado, empieza el dd/mm», «Web no operativa según ESMA» | ámbar discontinuo |
| `.lic` | «Licencia MiCA completa · Art. 59» | azul |
| `.ntf` | Notificación Art. 60 | ámbar |
| `.neu` / `.unk` | Neutros: «No aplica · monedero de autocustodia», «Sin servicios cripto MiCA en el registro», casos sin afirmar servicio | gris |
| `.inf` | Clasificación inferida | borde discontinuo |
| `.off` | Estado ya no vigente | tachado |

Veredicto: `.v-ok` (sí), `.v-no` (no) y `.v-neu` (figura en el registro, pero con un matiz, como «not yet operational»). El color nunca es el único indicador: cada pastilla lleva texto y, cuando procede, icono.

Las cuatro frases de la pastilla de España viven solo en `scripts/status_text.py` («Puede operar en España», «España no notificada», «Autorización retirada», «Autorizado, empieza el»); la ficha y el buscador deben decir exactamente lo mismo (`tests/test_status_text.py`).

## Tema claro y oscuro
- Oscuro automático con `prefers-color-scheme`, y elección manual guardada en `localStorage` (`data-theme` en `<html>`), con el botón `.theme` de la cabecera.
- `theme-color` propio para cada esquema; `color-scheme: light dark`.

## Móvil primero y accesibilidad
- Cortes en 980, 860, 820, 640, 560 y 380 px; a 560 px las pastillas pasan a varias líneas y las tarjetas ocupan una columna a 380 px.
- Enlace «Saltar al contenido», foco visible (`:focus-visible`), textos solo para lectores de pantalla (`.sr`), buscador con roles ARIA de combobox.
- Respeta `prefers-reduced-motion` y tiene estilos de impresión.

## Sitio estático y ligero
- HTML generado, un CSS, un JS; los datos del buscador (`assets/data.js`) se cargan solo al usarlo.
- Sin recursos de terceros para logotipos ni tipografía; el único script externo es GoatCounter, sin cookies y con SRI.

## Convenciones editoriales
- Títulos de marca: «¿Está X autorizado en España? MiCA y CNMV». Las meta descriptions no se cortan con «…» y conservan la respuesta y «Datos a dd/mm/aaaa» (`scripts/seo_meta.py`).
- Fichas editoriales (`data/editorial.json`): solo hechos con fuente primaria y fecha, con citas numeradas que enlazan a la lista de fuentes. El estado MiCA, el supervisor y la fecha salen siempre de ESMA.
- Fechas en formato dd/mm/aaaa. Tono informativo, sin opiniones ni recomendaciones; siempre «confirma en ESMA y la CNMV».
- Pie fijo: aviso «proyecto informativo sin ánimo de lucro, sin publicidad ni enlaces de afiliado» y fuentes.

## Open Graph y FAQ
- Cada página lleva `og:*` y `twitter:card summary_large_image` con `https://registromica.es/assets/og.png` (1200×630). La imagen se regenera en cada build con las tres cifras actuales (`scripts/og.py`; `tests/test_og.py`).
- Las páginas de marca llevan «Preguntas frecuentes» con `<details class="faq">` y su JSON-LD `FAQPage`; las respuestas deben coincidir con el veredicto visible.
