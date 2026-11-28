---
name: crear-web
description: Línea de producción de páginas web de la agencia (600 € + 30 €/mes de mantenimiento). Úsalo cuando el usuario pida hacer una web o un boceto de web para un cliente o prospecto, o cambios de mantenimiento en una web existente. Coordina copywriter, disenador, desarrollador-web y seo.
argument-hint: "<cliente> [boceto|completa|mantenimiento] [notas]  — ej: /crear-web ziro-sports boceto"
---

# Taller de webs de la agencia

Producto: **web de hasta 5 secciones por 600 € (pago único) + 30 €/mes de mantenimiento.** Alcance exacto en `agencia/servicios-y-tarifas.md`. Lo que se salga del alcance se presupuesta aparte (avísalo al usuario).

## Modos
- **boceto** → gancho comercial para un prospecto: 1 página, info pública, en horas. Sin cobrar.
- **completa** → la web contratada (600 €).
- **mantenimiento** → cambios del mes (30 €/mes, hasta 30 min de cambios pequeños) según `agencia/procesos/mantenimiento-web.md`.

## Flujo — modo completa
1. **Intake.** Si no existe `agencia/clientes/<cliente>/`, ejecuta el flujo de `nuevo-cliente`. Copia `agencia/plantillas/brief-web.md` a `agencia/clientes/<cliente>/web/brief-web.md` y rellénalo con lo que se sepa (brief del cliente, web/redes públicas con WebFetch). Lista al usuario los `[PENDIENTE]` críticos (logo, fotos, servicios, horarios, datos legales, dominio) y sigue con huecos.
2. **Plan** en `proyectos/<fecha>-web.md`: secciones, objetivo de conversión (llamada, WhatsApp, reserva, formulario), fechas.
3. **En paralelo:**
   - `copywriter` → `web/copy-web.md`: textos finales de cada sección (hero con titular + subtítulo + CTA, servicios, sobre nosotros, FAQ, contacto), `title` y `meta description` por página.
   - `disenador` → si no hay `diseno/identidad.md`, una identidad mínima (paleta HEX con contraste AA, 2 fuentes, estilo de foto) y dirección de arte de la web en `web/direccion-arte.md`.
   - `seo` → `web/seo-web.md`: keyword principal por página (intención local: "[servicio] en [ciudad]"), estructura H1–H2, datos para JSON-LD LocalBusiness, checklist de Google Business Profile.
4. **Construcción:** `desarrollador-web` con los tres documentos → `web/sitio/` + capturas en `web/capturas/`.
5. **Control de calidad (director):** mira las capturas tú mismo (Read). Checklist: ¿se entiende en 5 segundos qué hacen y cómo contactar? ¿CTA visible sin hacer scroll en móvil? ¿Coherente con la marca? ¿Cero datos inventados? ¿`[PENDIENTE]` listados? Si falla, devuelve al agente concreto (máx. 2 rondas).
6. **Entrega al usuario:** capturas, lista de pendientes del cliente y pasos para publicar (dominio, hosting, formulario). **No se publica ni se compra dominio sin OK explícito.** Actualiza el proyecto a ✅.

## Flujo — modo boceto
1. Recoge info pública del negocio (WebFetch de su Instagram/Google/web actual si abre; si no, lo que dé el usuario).
2. `copywriter` (textos cortos para 1 página, solo con datos verificables) → `desarrollador-web` en modo boceto → capturas.
3. Revisa las capturas y entrégale al usuario la captura móvil + un mensaje corto para enviar al prospecto ("te he hecho un boceto de cómo podría quedar tu web…"). Lo envía el usuario.

## Flujo — modo mantenimiento
Aplica el cambio con `desarrollador-web`, registra en `web/mantenimiento.md` (fecha, cambio, minutos) y avisa si el mes supera los 30 min incluidos.

## Reglas
- Nada se publica, despliega ni se cobra sin OK del usuario.
- Páginas legales = borrador a revisar por un profesional.
- Fotos y logos solo del cliente o con licencia libre verificada.
