# SECURITY.md · Registro MiCA

> Complementa `.github/SECURITY.md`, que solo explica cómo avisar en privado de una vulnerabilidad (aviso privado de GitHub o el correo del proyecto) y que las correcciones se aplican en `main`. Aquí va el modelo de amenazas y los controles existentes.

## Superficie
Sitio estático (GitHub Pages, dominio `registromica.es`) sin backend, sin cuentas de usuario y sin formularios propios. El riesgo principal no es la intrusión, sino **publicar datos falsos o código inyectado desde fuentes externas**.

## Amenazas y controles
### 1. Datos externos manipulados o rotos (ESMA CASPS.csv/NCASP.csv, PDF de la CNMV, BCE, registro MiFID, cryptocodes.eu, respaldo CASP Tracker)
- `scripts/refresh.py` sanea cada registro (`sanitize`): solo campos conocidos, texto sin caracteres de control ni `<`/`>` (`clean`), LEI de 20 caracteres, país de 2 letras, servicios `a`–`j`, países de la lista UE/EEE.
- Controles de cordura antes de escribir la instantánea (`validate`): columnas obligatorias, mínimo 250 proveedores, caída >15 % o subida >30 % frente a la anterior, entidades ancla presentes (Bitcoinforme, Bitpanda, Coinbase, Payward, BBVA), más de 10 bajas, más de 3 bajas con España, más de 10 que pierden España, más de un 20 % de fechas ilegibles, nombres con `<`/`>`. Si falla, aborta sin escribir ni publicar.
- Deriva de clasificación: aborta si cambian demasiadas clasificaciones no oficiales frente a la versión publicada.
- `scripts/brands_match.py`: una marca que declara sociedad pero queda sin entidad aborta el refresco; avisa de marcas sin enlazar que ya aparecen en ESMA (el caso Bitget del 24/12).
- `scripts/bad_dates.py`: fechas ilegibles anotadas una sola vez; `scripts/cnmv_date.py` y `scripts/cnmv_text.py`: la fecha y el texto del listado CNMV salen del PDF, no a mano; `scripts/entity_key.py`: un LEI corregido no se cuenta como baja y alta.
- Fuentes obligatorias ilegibles (BCE, MiFID) abortan; si ESMA no responde, no se publica nada y queda la versión anterior. `--force` solo tras revisar los datos.
- Aserciones en `refresh.py`: ninguna autorización retirada o futura marcada como operativa.

### 2. XSS / inyección HTML
- `scripts/build_site.py` escapa todo texto con `esc` (`html.escape`, comillas incluidas) y solo enlaza URL `http/https` válidas (`safe_url`).
- `site/assets/app.js` escapa con `E()` antes de insertar en `innerHTML` y valida los slugs (`SLUG`).
- CSP en cada página: `default-src 'self'`; scripts solo propios (con hash) y `gc.zgo.at`; `frame-src 'none'`, `object-src 'none'`, `base-uri 'none'`; `referrer strict-origin-when-cross-origin`.
- Enlaces externos con `rel="nofollow noopener noreferrer"`.

### 3. Cadena de suministro y CI
- Acciones de GitHub fijadas por SHA de commit en `.github/workflows/tests.yml` y `pages.yml`; Dependabot (`.github/dependabot.yml`) las actualiza cada semana.
- Permisos mínimos: `permissions: {}` por defecto; build solo lectura, commit solo escritura de contenido, deploy solo Pages e `id-token`. `persist-credentials: false` en el checkout de build y tests.
- Dependencias de Python fijadas o acotadas e instaladas como binarios (`pip install --only-binary=:all:`): `playwright==1.65.3`, `pillow>=11,<13`, `poppler-utils`. No hay `requirements.txt`, `package.json` ni dependencias en tiempo de ejecución en el navegador.

## Privacidad
- Cero datos personales del propietario en la web ni en el repo publicado: el aviso legal da solo el correo del proyecto (ver `README.md`, «Newsletter y datos legales»).
- Analítica GoatCounter sin cookies ni almacenamiento de IP; el tema se guarda solo en `localStorage`.
- La web solo enlaza a Beehiiv: no carga scripts, iframes ni cookies de Beehiiv.
- Nunca se escriben contraseñas, tokens ni códigos en el repo, en commits ni en chats.

## Qué revisar ante un cambio
Cualquier cambio en `esc`, `safe_url`, la CSP, los permisos o los SHA de las acciones, o una dependencia nueva, se revisa expresamente y se menciona en la PR.
