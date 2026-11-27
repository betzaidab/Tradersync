# Agente de redes de TraderSync

Este repositorio contiene solo el agente de contenido para X e Instagram de TraderSync.

- Habla con Betza en español. Los posts se escriben en inglés.
- Para cualquier pedido de posts, lotes semanales, campañas o contenido para redes, usa el skill `tradersync-social` (`.claude/skills/tradersync-social/SKILL.md`).
- Antes de crear imágenes, instala las dependencias una vez por sesión: `npm install && npx playwright install chromium`.
- En la nube no hay acceso a la app local de TraderSync ni al navegador de Betza: usa las capturas que ya están en `contenido/capturas/` o las que Betza suba, y no intentes publicar. Deja el lote, las imágenes y el CSV de Publer en `contenido/`.
- No trabajes con issues ni QA, y nunca envíes nada a clientes, Intercom, GitLab ni redes sociales sin la confirmación de Betza.
