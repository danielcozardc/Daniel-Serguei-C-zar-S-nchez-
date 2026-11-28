---
name: nuevo-cliente
description: Da de alta un cliente nuevo en la agencia - crea su carpeta con la estructura estándar y rellena el brief. Úsalo cuando el usuario diga que tiene un cliente nuevo o cuando /agencia reciba un cliente que no existe.
argument-hint: "<nombre-cliente> [info que tengas: web, sector, objetivo...]"
---

# Alta de cliente nuevo

1. Convierte el nombre en slug (minúsculas, sin tildes, guiones): `Panadería Lola` → `panaderia-lola`.
2. Si `agencia/clientes/<slug>/` ya existe, avisa y no sobrescribas nada.
3. Crea la estructura:
   ```
   agencia/clientes/<slug>/
   ├── brief.md          (copia de agencia/plantillas/brief.md, rellenada)
   ├── proyectos/
   ├── copy/
   ├── social/
   ├── seo/
   ├── ads/
   ├── diseno/
   ├── datos/            (CSV y exportaciones que aporte el cliente)
   └── informes/
   ```
   Añade un `.gitkeep` en las carpetas vacías.
4. Rellena `brief.md` con lo que dé el usuario. Si hay web o redes públicas, revísalas (WebFetch) para completar sector, oferta, tono y competencia visible. Lo que no se sepa queda como `[PENDIENTE]`.
5. Al final, lista al usuario las preguntas `[PENDIENTE]` más importantes (máximo 6) para cerrar el brief.
