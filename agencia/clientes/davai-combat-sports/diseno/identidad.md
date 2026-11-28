# Identidad visual — DAVAI Combat Sports

Documenta la identidad que **ya existe** en los 10 posts de `instagram/*.png` (1080×1350). No es una identidad nueva.
Fecha: 2026-11-28 · Fuente: muestreo de píxeles con PIL sobre los PNG + revisión visual.

## 1. Paleta (HEX muestreados de los PNG)
| Rol | HEX | Dónde aparece |
|---|---|---|
| Negro fondo | `#0A0A0A` | Fondo de todas las piezas (60–70 % del lienzo) |
| Rojo DAVAI | `#E30613` | V del logo, 2.ª línea de titulares, CTA, marcas de etiqueta, kickers |
| Blanco hueso | `#F2F2F2` | Logo, 1.ª línea de titulares, textos principales |
| Gris tarjeta | `#EBEBEB` | Fondo de las tarjetas de producto (mockups) |
| Brillo rojo | `#250B0C` → `#0A0A0A` | Degradado radial arriba-centro (resplandor rojo oscuro) |
| Panel oscuro | `#151515` + borde `#262626` | Fichas técnicas (post 04) |
| Divisor | `#2A2A2A` | Línea fina sobre el pie |
| Gris texto | `#BBBBBB` (párrafos) · `#DDDDDD` (fichas) | Texto secundario sobre negro |
| Gris micro | `#8A8A8A` | "DELANTERO / TRASERO" en tarjetas |

Colores de producto (swatches, no de marca): negro/rojo, rosa, blanco, azul marino, rojo, gris, verde oliva.

### Contrastes comprobados (WCAG 2.1; AA = 4,5:1 texto normal, 3:1 texto grande ≥24 px o ≥19 px bold)
| Texto / fondo | Ratio | Veredicto |
|---|---|---|
| `#F2F2F2` / `#0A0A0A` | 17,7:1 | AA y AAA, cualquier tamaño |
| `#BBBBBB` / `#0A0A0A` | 10,3:1 | AA, apto para párrafos |
| `#0A0A0A` / `#EBEBEB` | 16,6:1 | AA, texto oscuro en tarjeta |
| `#E30613` / `#0A0A0A` | **4,06:1** | Solo texto grande (titulares). **Falla en texto pequeño** |
| `#E30613` / `#250B0C` (zona del brillo) | 3,8:1 | Solo texto grande |
| `#F2F2F2` / `#E30613` (botón) | 4,36:1 | Solo grande/bold. Mejor `#FFFFFF` (4,88:1, AA) |
| `#8A8A8A` / `#EBEBEB` | **2,9:1** | Falla siempre. Usar `#666666` (4,8:1) o más oscuro |
| **Propuesta "rojo texto"** `#FF3340` / `#0A0A0A` | 5,47:1 | AA para texto pequeño rojo sobre negro (5,1:1 sobre `#151515`) |

Regla: `#E30613` para titulares, bloques y la V; `#FF3340` solo cuando el rojo vaya en texto < 24 px.

## 2. Tipografía (equivalentes libres en Google Fonts; no hay archivos de diseño en el repo, así que la identificación es visual)
| Uso | Lo que se ve | Equivalente Google Fonts |
|---|---|---|
| Logo "DAVAI" y titulares | Sans muy condensada y pesada, mayúsculas, interlineado ~0,9 | **Anton** (equivalente) |
| Etiquetas, kickers, pie, CTA | Condensada mayúsculas, tracking amplio (+0,2–0,4 em) | **Oswald** 500–600 (equivalente) |
| Párrafos (posts 04, 08, 09, 10) | Grotesca neutra, caja baja | **Inter** 400 (equivalente) |

Tamaños actuales aproximados (sobre 1080 px): titular 90–150 px · etiqueta producto 26 px · kicker/pie 20 px · párrafo 28 px · micro 10 px.

## 3. Elementos gráficos recurrentes
- **Logotipo**: "DAVAI" en blanco con la **V en rojo** + "COMBAT SPORTS" debajo en Oswald espaciada. Siempre arriba a la izquierda (x 60, y ≈65).
- **La V**: símbolo de marca. Versión heroica roja con textura desgastada/arañada (post 01), marca de agua roja oscura a baja opacidad (post 08), y V roja en el pecho de todas las prendas.
- **Lema fijo en el pie**: "HONOR · VALOR · RESPETO" (blanco, tracking amplio, abajo izquierda) en las 10 piezas; abajo a la derecha, una coletilla en rojo (disciplinas, colección, "Strong girls, better tomorrow"...).
- **Titular a dos tonos**: 1.ª línea blanca, 2.ª línea roja ("COLECCIÓN / FEMENINA", "ESTO / EMPIEZA").
- **Kicker** arriba a la derecha en rojo espaciado ("NUEVA", "6 COLORES", "TÚ DECIDES").
- **Tarjetas de producto**: rectángulo `#EBEBEB`, radio ~12 px, mockup plano delantero + trasero; debajo, barra roja vertical + punto de color + nombre en Oswald.
- **CTA**: botón rectangular rojo, texto blanco en Oswald espaciado.
- **Fondo**: negro con resplandor rojo radial arriba y vetas verticales sutiles; divisor fino `#2A2A2A` sobre el pie.
- **Producto**: ilustraciones/mockups planos vectoriales. Aún no hay fotografía real ni personas.

## 4. Sistema de plantillas Instagram
Retícula base: márgenes laterales 60 px, cabecera (logo + kicker) en y 60–135, pie con divisor en y 1233 y texto en y 1273.

**Post 4:5 (1080×1350)** — cabecera · titular a dos tonos (máx. 2 líneas, ≥96 px) · zona de contenido (V, foto o 1–2 tarjetas) · CTA opcional · pie con lema.
Zona segura: el grid del perfil muestra un recorte vertical 3:4 (≈1012 px de ancho centrados; verifícalo en la app). Mantén logo, titular y texto clave a ≥70 px de los bordes laterales.

**Carrusel (4:5, 3–7 diapositivas)** — D1 portada: titular + V o foto, sin tarjetas. D2…n: una idea por diapositiva (1 producto grande o 2 tarjetas como máximo, no 6). Última: CTA + lema. Paginación "02/05" en el lugar del kicker. Mantén el pie idéntico en todas para que el swipe se sienta continuo.

**Story 9:16 (1080×1920)** — Zona segura: deja libres los 250 px superiores (barra de progreso/perfil) y los 340 px inferiores (respuesta/stickers). Contenido entre y 250 y 1580. Logo a y ≈280; titular ≥110 px; sticker de encuesta/pregunta en el tercio central; fondo negro + brillo rojo.

**Reel – portada (1080×1920)** — Diseña dentro del recorte central 1080×1350 (feed) y comprueba también el 3:4 central del grid (1080×1440). Titular máx. 3 palabras en Anton ≥140 px, centrado en vertical entre y 400 y 1500; nada importante en los 340 px inferiores (caption y botones de la interfaz).

## 5. Do's & don'ts
**Sí**
- Fondo negro `#0A0A0A`, rojo como acento (≤ 20 % de la superficie salvo piezas heroicas de la V).
- Titular a dos tonos blanco/rojo en Anton; etiquetas en Oswald espaciada; párrafos en Inter.
- Lema "HONOR · VALOR · RESPETO" en el pie de cada pieza; logo arriba a la izquierda.
- Texto mínimo 28 px (sobre 1080) y titulares ≥ 90 px; una idea por pieza.
- Rojo pequeño en `#FF3340`; botones con texto `#FFFFFF`.

**No**
- No usar rojo `#E30613` para texto pequeño sobre negro ni gris claro sobre la tarjeta `#EBEBEB`.
- No cambiar la V de color (siempre roja), deformarla ni girarla.
- No añadir tipografías nuevas, degradados de colores ni más acentos aparte del rojo.
- No meter 6 tarjetas + titular + CTA en un solo post: en móvil cada tarjeta mide ~1,5 cm.
- No usar logos, fotos o elementos de marcas de terceros (marcas de guantes, ligas, gimnasios reconocibles).
- No presentar imágenes generadas por IA como fotos reales del producto.

## 6. Observaciones de mejora sobre las piezas actuales
1. **Contraste del rojo pequeño**: kickers y coletillas del pie ("BOXEO · MUAY THAI · MMA · BJJ", "COLECCIÓN FEMENINA") son rojo `#E30613` a ~20 px sobre negro: 4,06:1, no llegan a AA. Pasa a `#FF3340` (5,47:1) o súbelos a ≥ 24 px.
2. **Microtexto ilegible en móvil**: en un móvil de ~390 pt de ancho, el post se reduce a ~36 %; los 20 px del pie quedan en ~7 pt y "DELANTERO/TRASERO" (10 px, `#8A8A8A` sobre `#EBEBEB`, 2,9:1) desaparece. Mínimo 28 px para lo secundario; elimina el microtexto o ponlo en `#666666`.
3. **CTA incoherente con la fase**: "PÍDELO POR DM" (posts 05, 06, 07) promete venta cuando todavía no se vende. Cambiar por "DINOS TU COLOR", "ACTIVA NOTIFICACIONES" o "APÚNTATE A LA LISTA" con el mismo estilo de botón.
4. **Grid monótono y sin personas**: 7 de 10 posts repiten titular + rejilla de tarjetas grises; en el perfil parecen la misma pieza. Alterna con posts a sangre (foto de atleta, solo tipografía, V heroica) y prioriza la sesión de fotos real (pendiente en el brief). Unifica también las coletillas en inglés ("FOR A STRONGER TOMORROW", "STRONG GIRLS...") en un set fijo y cerrado.

## 7. Prompts de imagen (ambiente; para generar en Midjourney/Firefly/DALL·E)
Uso: fondos y ambiente. La ropa generada es orientativa; para enseñar producto real usa fotos de las muestras o compón el mockup encima.

**P1 · Gimnasio vacío (fondo de portada/story)**
> Dark underground combat gym at night, empty boxing ring with red ropes, worn black canvas floor, heavy bags hanging, single overhead spotlight creating a red-tinted glow at the top of the frame, deep black shadows, light haze, gritty concrete walls, cinematic low-key lighting, color palette strictly black #0A0A0A and deep red #E30613 with off-white highlights, wide shot, lots of negative space in the upper third for text, 35mm film grain, photorealistic, vertical 4:5 --no logos, text, brand names, people, neon colors, blue light

**P2 · Atleta femenina (colección femenina, "Guerrera")**
> Female Muay Thai athlete in her late 20s, focused determined expression, wearing a plain black cross-back sports top and high-waisted black leggings with a thin red side stripe, hands wrapped in plain red hand wraps, standing in a dark gym, sweat on skin, dramatic side lighting with a red rim light, black background fading into darkness, waist-up portrait, slightly low camera angle conveying strength, high contrast, muted skin tones, photorealistic sports editorial, vertical 4:5, empty space above the head for headline --no logos, text, visible brand marks, gloves with brands, smiling posing, bright colors, studio white background

**P3 · Atleta masculino (rashguard / sudadera)**
> Male MMA fighter in his 30s sitting on a bench after training, head slightly down, towel around neck, wearing a plain black long-sleeve compression rashguard with red panels on the sleeves, plain black hooded sweatshirt on the bench beside him, dim locker-room light, one warm overhead lamp with deep red ambient glow, black and dark red palette, quiet intense mood of discipline, medium shot, shallow depth of field, gritty film grain, photorealistic, vertical 9:16 with clear space in the top 30% --no logos, text, brand names, tattoos of real brands, blood, gore, bright colors
