# Web de Agencia Davai (landing de una página)

**Estado:** lista para revisar, **sin publicar**. Fecha: 2026-12-04.
Hecha a partir de `agencia/plantillas/web-base/`, con los textos finales de `copy/web-agencia.md` y la identidad de `diseno/identidad.md`.
**Formulario:** Netlify Forms (`data-netlify="true"`, formulario `boceto`, con honeypot anti-spam).

## Estructura
```
index.html            Landing (hero, problema, cómo funciona, qué incluye, precio, para quién,
                      casos [solo ejemplo], cómo trabajamos, garantía, FAQ, contacto)
gracias.html          Página de "enviado" si el formulario se envía sin JavaScript (noindex)
aviso-legal.html      BORRADOR legal, revisar con un profesional
privacidad.html       BORRADOR legal, revisar con un profesional (mejor con Facilita RGPD de la AEPD)
cookies.html          BORRADOR legal (la web no tiene analítica ni cookies de publicidad)
robots.txt, sitemap.xml
assets/css/styles.css Tokens de marca en :root (identidad §5)
assets/js/main.js     Menú móvil y envío del formulario sin recargar (Netlify)
assets/img/           logo.svg / logo-claro.svg (recorte del logo oficial), v.svg, favicons,
                      og.jpg (1200×630), ejemplo-cafe-prueba.webp (22 KB) y ejemplo-cafe-prueba-completo.webp (54 KB)
```

## Cómo desplegar en Netlify (solo con OK de Daniel)
1. Crea una cuenta gratuita en netlify.com.
2. **Opción rápida:** *Add new site → Deploy manually* y arrastra la carpeta `web/sitio/` entera.
   **Opción con Git:** *Import from Git*, elige el repositorio y pon como *Base directory* `agencia/clientes/agencia-davai/web/sitio`, sin comando de build y con *Publish directory* `.`.
3. En *Site configuration → Forms*, activa **Form detection** y vuelve a desplegar. Debe aparecer el formulario `boceto`.
4. En *Forms → Form notifications*, añade un aviso por email al correo de la agencia para que cada boceto pedido llegue al momento.
5. En *Domain management*, conecta el dominio (a nombre de Daniel). Netlify activa el HTTPS solo.
6. Busca y reemplaza `PENDIENTE-DOMINIO` por el dominio real en `index.html`, `robots.txt` y `sitemap.xml`.
7. Prueba el formulario real una vez publicado (Netlify solo procesa formularios en su hosting, no en local).

Plan gratuito de Netlify: 100 envíos de formulario al mes (comprobar condiciones actuales).

## Dónde cambiar cosas
- **Textos:** todo está en `index.html`, cada sección con su comentario (`<!-- HERO -->`, `<!-- PRECIO -->`…) y su `id` (`#hero`, `#problema`, `#como-funciona`, `#incluye`, `#precio`, `#para-quien`, `#casos`, `#como-trabajamos`, `#garantia`, `#faq`, `#contacto`).
- **Precio:** sección `#precio`, en el hero (chip "600 € + 30 €/mes", solo en escritorio), en el JSON-LD del `<head>` (`makesOffer`) y en `og.jpg`.
- **WhatsApp:** busca `PENDIENTE-NUMERO` (3 enlaces: botón flotante, FAQ y contacto) y pon el número con prefijo y sin `+` ni espacios, p. ej. `34600111222`. El mensaje precargado ya va codificado.
- **Colores y fuentes:** `:root` en `assets/css/styles.css`.
- **Quitar un pendiente:** cada uno está dentro de `<mark class="pend">…</mark>`. Cambia la etiqueta entera por el texto final.
- **Sección Casos:** cuando haya trabajos reales autorizados, se añade una tarjeta igual a la de Café Prueba dentro de `#casos`. La de DAVAI Combat Sports está preparada en el copy, pero no se ha puesto porque falta describir el trabajo real y el enlace.

## Pendientes (visibles en la web como [PENDIENTE: …])
| # | Dato | Dónde aparece |
|---|---|---|
| 1 | **Dominio** | canonical, og:url, og:image, JSON-LD, robots.txt, sitemap.xml (`PENDIENTE-DOMINIO`) |
| 2 | **Número de WhatsApp** | botón flotante, FAQ y contacto (`PENDIENTE-NUMERO`) y texto en contacto |
| 3 | **Email de la agencia** | contacto y textos legales |
| 4 | **Ciudad** (de Daniel / SEO local) | Problema (ejemplo "barbería en…") y contacto. Cuando se sepa, añadir "en [ciudad]" al title y a la descripción (coordinar con seo) y `addressLocality` al JSON-LD |
| 5 | **Instagram** | pie |
| 6 | **IVA** incluido o no | tarjeta de precio y aviso legal |
| 7 | **Hosting** incluido en los 30 €/mes o no, y a nombre de quién | Qué incluye (x2) y FAQ "¿El dominio es mío?" |
| 8 | **Permanencia** del mantenimiento (propuesta: 12 meses) | precio y FAQ |
| 9 | Qué pasa con la web si el cliente deja el mantenimiento | FAQ |
| 10 | Tiendas online: se ofrecen aparte o se derivan | FAQ |
| 11 | Plazo de respuesta al formulario (propuesto: 24 h laborables) | mensaje de éxito y gracias.html |
| 12 | Aprobar o cambiar la cita de Daniel | Cómo trabajamos |
| 13 | Cláusula RGPD de primera capa del formulario (comercial) | casilla de privacidad |
| 14 | Datos del titular (nombre/razón social, NIF, domicilio), plazo de conservación, proveedores | aviso-legal.html, privacidad.html |
| 15 | ~~Coherencia de plazos~~ ✅ resuelto: la tarifa ya dice 14 días | — |

Otros: los textos legales son **borradores** y hay que revisarlos con un profesional. Opcional por privacidad y velocidad: alojar las fuentes en local en vez de cargarlas desde Google Fonts.

## Decisiones de diseño
- Logo oficial (`logo.svg`, V limpia + wordmark) en la cabecera a 45 px de alto y `logo-claro.svg` en el pie sobre Noche. Solo se ha recortado el `viewBox` para quitar el margen; el dibujo es el mismo.
- La V azul como elemento gráfico: grande en el hero de escritorio, en marca de agua en el hero móvil, en la tarjeta de precio y en la garantía, y como viñeta en las listas de ventajas.
- Coral solo en etiquetas: "Boceto gratis en 48 h", "Precio de lanzamiento…", "Ejemplo" y "Boceto gratis".
- Sin testimonios, estrellas, contador de plazas ni logos de clientes. El caso de Café Prueba lleva la etiqueta "Ejemplo" dos veces (sobre la captura y en la ficha) y dice que es un negocio ficticio.
- El botón verde de WhatsApp de contacto usa `#0E7A40` (5,4:1 con texto blanco); el flotante es el verde oficial con un icono sin texto.

## Control de calidad (2026-12-04)
Capturas en `../capturas/`: `home-movil.png` (390×844, página completa), `home-escritorio.png` (1440×900, página completa), sus primeros pantallazos y `privacidad-movil.png`. Revisadas a ojo y corregidas (color del botón de la cabecera, etiquetas del formulario, placeholders cortados, casilla de privacidad, V duplicada en el hero, contraste del botón de WhatsApp).

| Comprobación | Resultado |
|---|---|
| Scroll horizontal en móvil (390 px) | OK: scrollWidth 390 = viewport. También en las 4 páginas secundarias |
| CTA visible en el primer pantallazo móvil | OK: "Pide tu boceto gratis" termina en y = 540 px (pantalla de 844) |
| Textos ≥16 px | OK: ningún texto por debajo de 16 px (comprobado por script) |
| Botones y enlaces táctiles ≥44 px | OK: botones de 48–56 px, menú de 48 px, WhatsApp flotante de 60 px y enlaces del pie de 44 px |
| Contraste AA | OK: Tinta/blanco 17,7:1, gris/Niebla 7,0:1, blanco/azul 6,7:1, Tinta/coral 6,9:1, azul claro/Noche 7,4:1, blanco/verde WhatsApp 5,4:1, pendientes 16,2:1 |
| Un solo `<h1>` | OK (1 en la home y 1 en cada página legal) |
| `title` ≤60 | OK: 51 caracteres |
| `meta description` ≤155 | OK: 150 caracteres |
| `alt` en imágenes | OK: 0 imágenes sin alt; los SVG decorativos llevan `aria-hidden` |
| `lang="es"` | OK |
| Enlaces internos y anclas | OK: todas las anclas `#…` existen y las páginas legales, gracias, robots, sitemap, og.jpg y favicons devuelven 200 |
| `tel:` / `wa.me` / mapa | `wa.me` montado con el mensaje del copy, pero **falta el número** (`PENDIENTE-NUMERO`). No hay `tel:` ni mapa porque el copy no los pide (servicio en remoto) |
| Imágenes | WebP de 22 KB (con `width`/`height` y `loading="lazy"`). Hero sin imagen de mapa de bits (SVG) |
| Marcadores `{{ }}` | OK: 0 |
| Peso total de la home | OK: **~184 KB** transferidos (HTML 30 KB, CSS 18 KB, fuentes 94 KB, logo 10 KB, captura 22 KB, JS 1 KB), muy por debajo de 1 MB |
| JSON-LD | `ProfessionalService` con oferta de 600 EUR, `areaServed` España. Faltan url/teléfono/email/ciudad reales (pendientes 1–4) |
| Formulario | Netlify Forms con honeypot, campos del copy, casilla de privacidad obligatoria y mensajes de éxito y error. Solo se puede probar de verdad una vez desplegado en Netlify |
| Pendientes `[PENDIENTE]` | Todos listados arriba (15) |
