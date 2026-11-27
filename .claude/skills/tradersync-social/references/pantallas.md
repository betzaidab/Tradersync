# Pantallas de la app para capturas

Rutas de la app de TraderSync (frontend v5). Úsalas para indicar exactamente qué capturar. Lista sacada del código el 26 de noviembre de 2026; si una ruta no carga, avisa en vez de inventar otra.

**De dónde salen las capturas:** de la cuenta demo de TraderSync o del entorno local de desarrollo con la cuenta de prueba (puerto 3000). Las credenciales no van en este skill; Betza las da o ya están en la memoria del agente. Nunca de la cuenta de un usuario real.

## Las que más sirven para redes

| Pantalla | Ruta | Para qué post |
| --- | --- | --- |
| Dashboard | `/dashboard` | Vista general (la tarjeta Insights tiene datos fijos, ver abajo; los widgets pueden tardar en cargar) |
| Cypher (coach con IA) | `/cypher` | Respuestas de la IA sobre los trades; "Cypher found this" |
| Calendario | `/reports/calendar` | Días verdes y rojos del mes; reto "show your month" |
| Overview de reportes | `/reports/overview` | Resumen de estadísticas |
| Por hora del día | `/reports/trade/hourly` | Tip: "find your best trading hour" |
| Por día de la semana | `/reports/trade/weekday` | Tip: "your worst day to trade" |
| Tiempo de holding | `/reports/trade/hold-time` | Tip: "you hold losers longer than winners" |
| Errores (mistake tags) | `/reports/tags/mistakes` | Tip: cuánto cuestan tus errores |
| Setups | `/reports/tags/setups` | Tip: qué setup te da dinero |
| What-If | `/reports/performance/what-if` | "What if you'd cut your losers at 1R?" |
| Evaluador | `/reports/performance/evaluator` | Evaluación de la estrategia |
| Comparativo | `/reports/performance/comparative` | Comparar periodos o estrategias |
| MFE / MAE | `/reports/exit-stats/mfe-mae` | Educación: salidas tempranas o tardías |
| Market Replay | `/market-replay` | Lanzamientos y videos del simulador |
| Playlists | `/playlists` | Tip: practicar setups con playlists |
| Journal | `/journal` | El diario del día con notas |

## Otras rutas de reportes

- Mercado: `/reports/market/index-change`, `/reports/market/opening-gap-dollar`, `/reports/market/opening-gap-percent`
- Opciones: `/reports/options/call-put`, `/reports/options/spreads`
- Ticker: `/reports/ticker/symbols`, `/reports/ticker/sectors`, `/reports/ticker/percent-change`, `/reports/ticker/vol-change`
- Trade: `/reports/trade/cost`, `/reports/trade/entry-price`, `/reports/trade/month`, `/reports/trade/side`, `/reports/trade/volume`, `/reports/trade/year`
- Salidas: `/reports/exit-stats/rolling-exit`
- Simulador What-If: `/reports/whatifsimulator`

## No usar para cifras (datos de ejemplo fijos)

Comprobado en el código el 26 de noviembre de 2026. Estas partes muestran valores fijos de ejemplo, no datos de la cuenta, así que sus números no pueden aparecer en un post:
- Tarjeta **Insights** del dashboard (82%, $3k/day, "Skip trading after 2 PM — saves 68%"…): `InsightsWidget.vue`.
- "**Potential edges detected**" de Cypher en el reporte por hora ("Morning Trading (8:00AM)", "Autumn Rise"): `useHourlyInsights.ts`, marcado como simulación.

Si hace falta mostrarlas, que sea como imagen de la función, sin citar ni resaltar cifras. Los reportes con tabla (Weekday, Hourly, Mistakes, Setups, etc.) sí calculan sus datos.

## Antes de capturar

- Oculta o recorta el nombre de usuario, el correo y el número de cuenta del bróker. El panel de Cypher saluda con el nombre de usuario ("Hi <usuario>"): recórtalo fuera.
- Asegúrate de que la tabla muestre todas las filas antes de afirmar un orden ("el más caro", "el tercero"); si no caben, usa una ventana más alta.
- Usa el tema oscuro: es el que coincide con la marca.
- Anota en el lote la ruta y el rango de fechas que se usó, para poder repetir la captura.
