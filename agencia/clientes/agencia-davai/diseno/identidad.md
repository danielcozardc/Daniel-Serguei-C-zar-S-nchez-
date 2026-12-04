# Identidad visual — Agencia Davai
Fecha: 2026-12-04 · Logo oficial: **la V azul con textura que ha aportado Daniel** (`logo/logo-original-v.png`). Esta identidad sale de ella; no se ha diseñado otro símbolo. Solo se han añadido el wordmark, las versiones y la V vectorizada.

## 1. Relación con DAVAI Combat Sports → opción (b): hermana diferenciada
- **Comparte** el nombre, la V como símbolo y la actitud (directa, sin rodeos). Así se ve que las dos marcas son de la misma familia.
- **Se diferencia** en el color (azul en lugar de rojo), el fondo (blanco en lugar de negro) y el tono (cercano y tranquilo, no de combate).
- **Por qué:** al cliente (barbero, fisio, hostelero de 30–55 años) le preocupa fiarse de alguien y que no le dejen la web a medias. El rojo y negro de DAVAI transmiten lucha y agresividad, que es justo lo que no buscamos aquí. El azul transmite confianza y seriedad, y la textura grunge de la V conserva el carácter de la marca hermana. Además, si las dos usaran rojo, en Google y en Instagram se confundirían.

## 2. Paleta (contraste WCAG 2.1 calculado con la fórmula de luminancia relativa)
| Rol | HEX | Uso |
|---|---|---|
| Azul Davai | `#1D4ED8` | La V, botones, enlaces, detalles. Es el color del logo oficial (muestreado: `#1D4ED8`) |
| Azul hover | `#1A3FAE` | Hover/pulsado de botones |
| Tinta | `#121826` | Titulares y texto |
| Gris texto | `#4B5565` | Texto secundario y descriptor del logo |
| Blanco | `#FFFFFF` | Fondo principal |
| Niebla | `#F3F6FC` | Fondo de secciones alternas |
| Línea | `#DCE3EF` | Divisores y bordes de tarjeta (decorativo; no lo uses para bordes de inputs) |
| Noche | `#0E1422` | Fondo oscuro (footer, stories, piezas nocturnas) |
| Noche alt | `#172036` | Tarjetas sobre Noche |
| Azul claro | `#7DA2FF` | Enlaces y texto azul **sobre fondo oscuro** |
| Coral (acento) | `#FF7A59` | Solo para etiquetas tipo "Boceto gratis", con texto Tinta. Máximo 5 % de la superficie |

| Combinación | Ratio | Veredicto |
|---|---|---|
| Blanco sobre `#1D4ED8` (botón) | 6,70:1 | AA para texto de cualquier tamaño |
| `#1D4ED8` sobre blanco (enlace/texto) | 6,70:1 | AA |
| `#1D4ED8` sobre Niebla `#F3F6FC` | 6,19:1 | AA |
| Blanco sobre `#1A3FAE` (hover) | 8,88:1 | AAA |
| Tinta sobre blanco / Niebla | 17,73 / 16,38:1 | AAA |
| Gris texto sobre blanco / Niebla | 7,54 / 6,96:1 | AAA / AA |
| `#F5F7FB` sobre Noche / Noche alt | 17,15 / 15,10:1 | AAA |
| `#A7B0C0` sobre Noche / Noche alt | 8,42 / 7,42:1 | AAA |
| Azul claro `#7DA2FF` sobre Noche / Noche alt | 7,43 / 6,54:1 | AA |
| Tinta sobre Coral | 6,91:1 | AA |
| **`#1D4ED8` sobre Noche** | **2,74:1** | **Nunca para texto.** Solo la V en tamaño grande (ver §4) |

## 3. Tipografías (Google Fonts, licencia OFL)
- **Bricolage Grotesque 800** (títulos y wordmark "davai" en minúscula). Es una grotesca con carácter, cercana y algo artesanal: encaja con "negocio local" y se distingue de la Anton condensada de DAVAI CS.
- **Inter 400/600** (texto, botones y descriptor "AGENCIA DIGITAL" en mayúsculas con tracking amplio). La comparte con la marca hermana y se lee muy bien en móvil.
- Carga: `https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@700;800&family=Inter:wght@400;600&display=swap`
- Tamaños en piezas de 1080 px: titular ≥ 88 px, texto ≥ 30 px. En la web: cuerpo 17 px y H1 con `clamp(2.2rem, 6vw, 3.6rem)`.

## 4. Logotipo (`diseno/logo/`)
| Archivo | Qué es | Cuándo usarlo |
|---|---|---|
| `logo-original-v.png` | Original de Daniel (1254², transparente) | Master. No editar |
| `v-textura.png` | La V original recortada y limpia de halo, transparente (938×829) | Para componer piezas grandes |
| `isotipo.png` | V con textura sobre blanco, 1080² | **Avatar de Instagram, Google Business y WhatsApp** |
| `isotipo-oscuro.png` | V con textura sobre Noche, 1080² | Stories o portadas oscuras; no como avatar |
| `logo.png` / `logo-claro.png` | Logo horizontal 1600×400 con textura (sobre blanco / sobre Noche) | Cabeceras de redes, PDF, propuestas, presentaciones |
| `logo.svg` / `logo-claro.svg` | Logo horizontal 100 % vectorial (V limpia + texto en trazos), fondo transparente | Cabecera de la web, firma de email, impresión |
| `v-limpia.svg` / `isotipo.svg` | V vectorizada sin textura (suelta / sobre cuadrado blanco) | Tamaños pequeños, vinilo, bordado, sello |
| `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png` | V limpia sobre placa blanca redondeada | Favicon e icono de la web |

- **V con textura vs. V limpia:** usa la textura cuando la V mida **≥ 120 px** de alto en pantalla o ≥ 3 cm impresa (avatar, posts, portadas, PDF). Por debajo, las salpicaduras se convierten en ruido. Usa la limpia para el favicon, la cabecera web (< 64 px), los iconos, el vinilo, el bordado y la serigrafía a una tinta.
- **Composición:** V a la izquierda; a su derecha "davai" (Bricolage 800, Tinta o `#F5F7FB`) y debajo "AGENCIA DIGITAL" (Inter 600, tracking justificado al ancho del wordmark). La V mide lo mismo que el bloque de texto.
- **Área de respeto:** alrededor del logo, deja libre la mitad del ancho de la V. Tamaño mínimo: logo horizontal de 140 px de ancho; V suelta de 16 px (solo la limpia).
- **Sobre oscuro:** la V azul sobre Noche da 2,74:1. Se lee en tamaño grande, pero por debajo de 48 px usa la placa blanca, como en el favicon. Sobre fotos, coloca siempre la V encima de una zona clara o de una placa blanca.

## 5. Tokens CSS (pegar en `:root` de `agencia/plantillas/web-base` al copiarla)
```css
:root{
  --c-bg:#ffffff;        /* fondo */
  --c-alt:#f3f6fc;       /* secciones alternas (Niebla) */
  --c-text:#121826;      /* Tinta, 17,7:1 sobre bg */
  --c-muted:#4b5565;     /* 7,5:1 sobre bg, 7,0:1 sobre alt */
  --c-brand:#1d4ed8;     /* Azul Davai */
  --c-brand-ink:#ffffff; /* 6,7:1 sobre brand */
  --c-line:#dce3ef;      /* decorativo */
  --f-title:"Bricolage Grotesque",system-ui,sans-serif;
  --f-text:"Inter",system-ui,sans-serif;
}
.btn:hover{background:#1a3fae;border-color:#1a3fae}
```

## 6. Iconos y fotografía
- **Iconos:** de trazo (línea 2 px, extremos redondeados, esquinas suaves) en Tinta o Azul, a 24/32 px. Usa sets libres como Lucide o Tabler (licencia MIT/ISC). No uses iconos rellenos de colores ni emojis como iconos.
- **Foto:** negocios locales reales y personas trabajando (barbero cortando, fisio con paciente, cocina en marcha), con luz natural de día, colores reales algo cálidos, encuadre medio y manos en acción. También capturas reales de las webs sobre un móvil. Sin bancos de imagen de "oficina corporativa". Las imágenes generadas con IA se marcan como ilustrativas y nunca se presentan como clientes ni como resultados.
- **Gráfico de marca:** usa la V como marca de agua grande, recortada en una esquina al 6–8 % de opacidad, o la V limpia como viñeta en las listas de ventajas.

## 7. Do's & don'ts
**Sí**
- Fondo blanco o Niebla. El azul ocupa como mucho un 15 % de la pieza y la V azul es el único elemento de color fuerte.
- Una idea por pieza, titular corto en Bricolage y CTA en botón azul con texto blanco.
- El logo oficial de Daniel siempre igual. En tamaños pequeños, la V limpia.
- Enseña el trabajo real (bocetos, capturas, el caso de DAVAI CS con permiso) y no prometas resultados.

**No**
- No cambies el color de la V (nada de rojo, degradados ni blanco), no la deformes, no la gires y no añadas sombras ni contornos.
- No pongas texto azul `#1D4ED8` sobre fondos oscuros: usa `#7DA2FF`. No pongas texto gris claro sobre Niebla.
- No mezcles en una misma pieza el rojo `#E30613` ni la Anton de DAVAI Combat Sports: cada marca tiene su paleta.
- No uses más tipografías, ni el coral para texto pequeño, ni el coral en botones.
- No uses la V con textura por debajo de 120 px ni metas el logo sobre fotos recargadas.
- No uses logos, fotos o marcas de terceros sin derechos, ni testimonios o métricas inventadas.
