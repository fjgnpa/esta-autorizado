# PRODUCT.md · Registro MiCA

> Complementa `README.md` (uso, clasificación, dominio, logos, SEO) y `site/metodologia.html` (detalle público de la clasificación); no los repite.

## Qué es
Buscador en español del registro provisional MiCA de ESMA, cruzado con el listado de proveedores de la CNMV, para personas en España que quieren saber si un exchange o plataforma cripto está autorizado y si puede operar aquí. Proyecto independiente: no es el registro oficial de ESMA ni de la CNMV.
El producto es el dato exacto. Todo lo demás (SEO, X, foros, newsletter) sirve para que ese dato llegue a quien lo busca.

## Prioridad 1: precisión
- Un dato caducado o erróneo es una alarma del mismo día: se corrige y se avisa al propietario ese día, antes de cualquier trabajo de crecimiento.
- Los refrescos de datos y los arreglos de datos caducados se publican sin pedir permiso. Cualquier otro cambio de texto, función o diseño necesita aprobación del propietario.
- Cada cifra o estado que se afirma (web, X, foros, newsletter) se comprueba antes en la fuente oficial o en la web en vivo. «Existe» o «está publicado» no basta: hay que confirmar el valor real, una sola vez, con la fecha del archivo de ESMA.
- La web dice siempre la fecha de los datos («Datos a dd/mm/aaaa») y remite a ESMA y a la CNMV para confirmar.

## Regla de primera aparición
- `scripts/build_site.py` calcula, para cada sociedad, la instantánea más antigua de `data/snapshots/` en la que aparece (comparando con `same_provider` de `scripts/entity_key.py`, para que un LEI corregido no cuente como alta).
- Si esa primera instantánea no es el primer archivo del histórico, la ficha dice «En nuestro seguimiento del registro apareció por primera vez en la instantánea del dd/mm/aaaa». Si ya estaba en el primer archivo, no se afirma nada.
- También se registran las reapariciones («Dejó de figurar en el archivo del … y volvió a aparecer en el del …»).
- Esa fecha entra en el `lastmod` de la ficha. Nunca se usa la fecha del build ni una fecha posterior a la primera aparición real.

## Matices oficiales: no simplificar
| Caso | Cómo se trata |
|---|---|
| Base legal | `ac_legal_basis` de ESMA manda: «Article 63» → licencia CASP (Art. 59); «Article 60» → notificación de entidad ya supervisada. Si falta, `data/overrides.json` y después la inferencia, marcada como tal (pastilla discontinua). |
| `startingLater` | Autorizado con fecha de inicio futura: «Autorizado, empieza el dd/mm». No cuenta como activo ni como «puede operar en España» hasta ese día. |
| `withdrawn` | Fecha de fin pasada: «Autorización retirada». No cuenta en ningún total. |
| `undetermined` | Vía no determinada (confianza baja): se muestra como no determinado, sin asignar Art. 59 ni Art. 60. |
| «not yet operational» | ESMA anota así la web de algunas sociedades (hoy Bitget EU GmbH, en la nota de `data/brands.json`). Se dice que figura en el registro con España entre sus países, con veredicto neutro y la pastilla «Web no operativa según ESMA»; nunca que ya presta servicio. |
| Marca vs sociedad | Lo que cuenta es la sociedad que presta el servicio, no la marca. Una marca sin sociedad: «No figura», o neutro para monederos de autocustodia («No aplica») y bancos/pagos («Sin servicios cripto MiCA en el registro»). |

## Modelo y posicionamiento
- Sin ánimo de lucro, sin publicidad ni afiliados, hasta 500 suscriptores de la newsletter o hasta que el primer patrocinador o socio escriba por su cuenta. El pie («proyecto informativo sin ánimo de lucro, sin publicidad ni enlaces de afiliado») no se toca antes de ese momento.
- La métrica semanal es el número de suscriptores de la newsletter (Beehiiv).
- Nunca se publican datos personales del propietario en la web (nombre, domicilio, correo personal). El contacto es el correo del proyecto.

## Crecimiento: SEO/AEO con datos públicos
- Páginas pensadas para responder preguntas concretas: «¿Está X autorizado en España?», con FAQ y JSON-LD (`FAQPage`, `BreadcrumbList`, `Dataset`). Estructura portada → país → ficha, toda ficha a ≤2 clics (detalle en `README.md`, sección SEO).
- No usamos Google Search Console: el seguimiento se hace con datos públicos (búsquedas, resultados visibles, `site:`, GoatCounter).
- Distribución: X (@registromica), siempre con datos verificados y enlace, y solo tras aprobación del propietario; foros en español (Rankia, Reddit), con borradores sujetos a su aprobación. Forocoches está aparcado (registro por invitación).
- Objetivo: ser la referencia en español sobre el registro MiCA, por delante de mica.exchange, casptracker.eu, vasptracker.com y northpoint.fi.
