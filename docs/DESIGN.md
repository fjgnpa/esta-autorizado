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

## Reglas anti-slop (revisión de diseño)
Adaptadas de la skill `ui-design-anti-slop-review`. La moderación gana a la decoración: superficies neutras, patrones conocidos, datos reales y lenguaje llano; después se revisa la pantalla renderizada y se borra lo que no se gana su sitio.

**Maquetación y estabilidad**
- Ancho: `.wrap` (1160 px) en portada y `/marcas`; `.wrap.narrow` (860 px) en fichas, marcas, países y páginas de lectura. No mezclar anchos dentro de un mismo tipo de página. Todo se alinea al borde izquierdo del contenedor.
- Menos bordes y nunca cajas dentro de cajas. Nada de franjas gruesas de color a la izquierda: el aviso editorial (`.ed-note`) lleva borde completo fino.
- Sin saltos de maquetación: las imágenes llevan `width`/`height`; el buscador y sus sugerencias no deben desplazar el contenido.

**Color, medios e iconos**
- Color solo con significado. Superficies neutras; verde, rojo y ámbar solo para el estado MiCA y los avisos.
- Cero degradados, resplandores ni fondos «aurora». Las únicas funciones `gradient()` admitidas son máscaras de desvanecido (bordes del carrusel de marcas), que no pintan color.
- Sin puntos verdes decorativos ni falsos indicadores «en directo»: el registro se actualiza por instantáneas, no en tiempo real. La fecha va como texto llano («Registro ESMA · actualizado dd/mm/aaaa»).
- Sin emojis como iconos ni `✨`; los iconos son SVG monocromos del propio sitio.

**Pastillas: el veredicto sí, lo redundante no**
- Se conservan porque son el veredicto que se lee en 3 segundos: las pastillas de la cabecera de marca y ficha (estado en España y tipo de autorización), el bloque `.verdict`, las pastillas de los resultados del buscador y la leyenda de la metodología.
- En los listados, el estado va como texto con icono (`.st`), sin fondo de pastilla.
- Un estado normal o vacío no lleva pastilla: en el historial, «+0» y «−0» se muestran como texto neutro (`.d0`); solo las altas y bajas reales llevan pastilla.

**Tipografía y datos**
- Escala de 4 tamaños en variables CSS: `--fs-s` 13 px (metadatos, pastillas, pie), `--fs-b` 16 px (texto, navegación, formularios), `--fs-l` 20 px (subtítulos y cifras secundarias) y `--fs-xl` 32 px (titulares y cifras principales). Única excepción: `--fs-logo`, las iniciales de un logotipo, proporcionales al mosaico. No añadir tamaños sueltos.
- Sin antetítulos en mayúsculas sobre los titulares. Los antetítulos (`.eyebrow`) y rótulos de sección (`.kick`) son texto pequeño normal, sin caja ni mayúsculas.
- Sin caracteres raros (`¶`, `§`). Fechas visibles siempre en dd/mm/aaaa. `font-variant-numeric: tabular-nums` en cifras y columnas numéricas (`.stats dd`, `.facts dd`, `.tl-figs dd`, fechas del historial, contadores).

**Texto y honestidad**
- Texto llano y funcional, sin coletillas de marketing ni texto de ayuda redundante. Botones con verbo + objeto («Suscribirme», «Ver las 114 marcas»). Ninguna cifra que no salga del registro.

**Componentes**
- Un solo botón primario por vista; el resto, `btn-ghost`. Fila o tarjeta entera clicable con hover sutil. Sin modales.

## Bucle obligatorio antes de un PR de interfaz («Critícalo y borra más»)
Antes de abrir cualquier PR que toque diseño, generar el sitio, renderizar en navegador la muestra (portada, `/marcas`, `marca/bitget`, `marca/binance`, `marca/okx`, una ficha `p/`, `cambios.html`) a 1280 px y 390 px, en claro y oscuro, y pasar cinco veces:
1. **Borrado:** fuera banners, bloques decorativos, antetítulos y texto de ayuda redundante.
2. **Color e iconos:** fuera colores sin significado, degradados, resplandores, emojis, `✨`, puntos verdes falsos y pastillas en estados normales.
3. **Jerarquía y componentes:** como mucho un botón primario por vista, mismos controles para las mismas acciones, ningún modal anidado.
4. **Texto y datos:** cada botón nombra su acción, sin coletillas de marketing, sin cifras inventadas, fechas y números en un solo formato.
5. **Maquetación e interacción:** mismo borde izquierdo, ancho coherente por tipo de página, sin bordes anidados, hover en filas clicables y sin saltos de maquetación.

Después, la comprobación `verify-registromica`. El PR lo revisa el propietario; nada de diseño se fusiona sin su OK.
