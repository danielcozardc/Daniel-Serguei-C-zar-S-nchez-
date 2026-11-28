# Plantilla base de webs de la agencia

**No editar aquí.** El `desarrollador-web` la copia a `agencia/clientes/<cliente>/web/sitio/` y sustituye los `{{MARCADORES}}`.

- Marca: cambia los tokens de `:root` en `assets/css/styles.css` (colores con contraste AA, fuentes).
- Secciones: inicio, servicios, nosotros, galería, opiniones (solo reseñas reales; si no hay, borrar), FAQ, contacto (formulario + mapa). Máx. 5 bloques principales en el servicio estándar.
- WhatsApp flotante, menú móvil, JSON-LD LocalBusiness, Open Graph, robots y sitemap incluidos.
- Legales (`aviso-legal`, `privacidad`, `cookies`): borradores a revisar por un profesional.
- Formulario: Netlify Forms (`data-netlify="true"`) o Formspree (`action="https://formspree.io/f/…"`): deja solo uno.
- Antes de entregar: `grep -n "{{" -r .` no debe devolver nada (o solo lo listado como pendiente).
