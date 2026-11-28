# 🧠 Agencia de marketing digital con agentes IA

Una agencia completa dentro de Claude Code: un **director** que recibe encargos y un **equipo de 8 especialistas** que trabajan en paralelo.

```
                    ┌──────────────────────┐
     Tú ──encargo──▶│  /agencia (director) │──entrega──▶ Tú
                    └──────────┬───────────┘
          ┌──────────┬─────────┼──────────┬──────────┐
          ▼          ▼         ▼          ▼          ▼
     estratega  copywriter  social-media  seo     paid-ads
                    disenador   analista   comercial
```

## Cómo se usa

| Quieres… | Escribe |
|---|---|
| Dar de alta un cliente | `/nuevo-cliente Panadería Lola, web panaderialola.es, quieren más pedidos online` |
| Un encargo completo | `/agencia panaderia-lola campaña de Navidad en Instagram y Meta Ads, 500€` |
| Un especialista concreto | "Usa el agente **seo** para auditar la web de panaderia-lola" |
| Hacer una web (600 € + 30 €/mes) | `/crear-web panaderia-lola completa` |
| Boceto de web para un prospecto | `/crear-web barberia-x boceto` |
| Captar un cliente | "Usa el agente **comercial** para preparar una propuesta para Gimnasio Titan" |
| Informe mensual | `/agencia panaderia-lola informe de noviembre` (deja los CSV en `clientes/panaderia-lola/datos/`) |

## El equipo
| Agente | Rol |
|---|---|
| `estratega` | Análisis de negocio, competencia, personas, objetivos, plan 30/60/90 |
| `copywriter` | Webs, emails, anuncios, captions, guiones de vídeo |
| `social-media` | Calendario editorial, ideas de contenido, comunidad |
| `seo` | Keywords, auditorías, arquitectura web, blog, SEO local |
| `paid-ads` | Meta, Google, TikTok y LinkedIn Ads: plan, estructura, tests |
| `disenador` | Identidad visual, dirección de arte, prompts de imagen, piezas HTML→PNG |
| `analista` | Medición, análisis de datos, informes mensuales |
| `comercial` | Prospección, propuestas, presupuestos, onboarding |
| `desarrollador-web` | Webs estáticas rápidas desde la plantilla base, bocetos y mantenimiento |

Definiciones en `.claude/agents/`. Director y alta de clientes en `.claude/skills/`.

## Estructura
```
agencia/
├── servicios-y-tarifas.md   ← pon aquí TUS precios
├── plantillas/              ← brief, propuesta, informe, brief-web, web-base/
├── procesos/                ← mantenimiento-web.md
├── comercial/prospectos/    ← clientes potenciales
└── clientes/<cliente>/      ← todo el trabajo de cada cliente
    ├── brief.md · estrategia.md · propuesta.md
    ├── proyectos/ copy/ social/ seo/ ads/ diseno/ datos/ informes/
```

## Reglas de la casa
1. **Nada sale fuera sin tu OK**: la agencia prepara posts, emails, campañas y facturas; tú decides publicar, enviar o gastar.
2. **Cero datos inventados**: las estimaciones van marcadas como `(estimación)`; los testimonios, reales o no van.
3. **Todo en la carpeta del cliente.**

## Primeros pasos
1. Rellena tus precios en `servicios-y-tarifas.md`.
2. Da de alta tu primer cliente con `/nuevo-cliente`.
3. Lanza el primer encargo con `/agencia`.
