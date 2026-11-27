# Cómo crear las imágenes

Las imágenes se generan con `scripts/render_images.mjs`: una plantilla HTML con el diseño de la marca alrededor de la **captura real**, exportada a PNG con Playwright. La captura nunca se redibuja.

Requiere Node y Playwright. Por defecto usa el Playwright de `D:/claude/tradersync-frontend-v5/node_modules`; si no existe, define `PLAYWRIGHT_PATH`. Sin Node ni Playwright (por ejemplo en claude.ai), entrega los briefs de imagen del paso 4 en su lugar.

## Pasos

1. **Recorta la captura** a la zona que importa (tabla, gráfico) y oculta lo personal (el saludo de Cypher "Hi <usuario>", correos, cuentas). Recortar con Playwright: abrir el PNG como `file:///` y `page.screenshot({ clip })`.
2. **Mide las zonas a resaltar** en píxeles del recorte: `[x, y, ancho, alto]` (por ejemplo, la fila de la tabla o una columna). Abre el recorte y ubica las coordenadas; no adivines.
3. **Escribe un `spec.json`** en `contenido/imagenes/AAAA-MM-DD/ideaN/` (formato abajo).
4. **Ejecuta** `node scripts/render_images.mjs contenido/imagenes/AAAA-MM-DD/ideaN/spec.json`. Si avisa `WARNING missing images`, revisa las rutas.
5. **Mira cada PNG** antes de entregarlo: textos cortados, tablas pegadas al borde, resaltados desplazados o espacios vacíos. Ajusta `titleSize` o el ancho de la imagen y vuelve a exportar.

## Formato del spec

```json
{
  "logo": "../../../capturas/tradersync-logo-white.webp",
  "outDir": ".",
  "slides": [
    {"file": "x.png", "size": "x", "label": "Tip",
     "title": "Línea uno.<br>Línea dos.", "titleSize": 56,
     "note": "TraderSync demo account",
     "image": {"src": "../../../capturas/AAAA-MM-DD/recorte.png", "w": 690, "h": 285, "width": 740,
               "highlights": [{"box": [8, 82, 674, 40]}, {"box": [8, 162, 674, 40], "thin": true}]}},
    {"file": "ig-1.png", "size": "ig", "label": "Tip", "title": "Gancho del carrusel.", "counter": "1 / 6"},
    {"file": "ig-6.png", "size": "ig", "label": "Tip", "title": "Cierre.",
     "cta": "Start Your 7-Day Free Trial", "url": "tradersync.com", "counter": "6 / 6"}
  ]
}
```

- `size`: usa siempre `ig` (1080×1350); el mismo juego sirve para X e Instagram. **Una sola imagen por post** (`img-1.png`). `x` (1600×900) queda solo por si Betza pide una imagen horizontal.
- `image.w` y `image.h`: tamaño real del recorte en píxeles. `image.width`: ancho con el que se muestra. En `x`, hasta unos 740 px para que no toque el borde. En `ig`, hasta unos 900 px.
- `highlights`: contornos morados en coordenadas del recorte. `thin: true` para los secundarios. Un solo contorno grueso por imagen.
- `note`: "TraderSync demo account" en toda imagen con datos de la cuenta demo. `counter` ("2 / 6") en las diapositivas de solo texto.
- El texto acepta `<br>` para cortar líneas. Escapa `&` como `&amp;`.
- El logo blanco oficial está en `contenido/capturas/tradersync-logo-white.webp` (copiado de `tradersync-frontend-v5/public/images/brand/whiteLogo.webp`).

## Reglas

- Todo texto de la imagen sale del post aprobado; no agregues cifras que no estén en la captura.
- Una sola imagen por post: `img-1.png`.
- **Tiene que detener el scroll:** el gancho del post en grande (título de 64 a 84 px), un solo foco visual (la fila o la cifra resaltada), y nada de pasos numerados, listas ni párrafos. Si hace falta explicar pasos, van en el texto del post, no en la imagen.
- Las imágenes no entran en el CSV de Publer (necesita enlaces públicos). Betza las adjunta a cada post en Publer; indícale qué archivo va en cada post.
