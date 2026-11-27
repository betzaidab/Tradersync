# TraderSync Social Agent

Agente de Claude Code que prepara los posts semanales de TraderSync para X e Instagram: 3 posts por semana (lunes, miércoles y viernes), una imagen por post, el mismo texto en las dos redes, con revisión de marca y CSV para Publer.

## Uso
1. Abre este repositorio en Claude Code (en la nube o local).
2. Pide: `/tradersync-social arma el lote de la semana del <fecha>`.
3. Revisa el lote en `contenido/semana-AAAA-MM-DD.md`, aprueba los posts y descarga el CSV de `contenido/publer/`.

## Estructura
- `.claude/skills/tradersync-social/`: el agente (flujo, guía de marca, competencia, scripts).
- `.claude/agents/revisor-marca.md`: el revisor de marca.
- `contenido/`: lotes, capturas aprobadas, imágenes y CSV.
