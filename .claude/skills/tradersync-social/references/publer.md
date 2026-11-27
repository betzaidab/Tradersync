# Publer: carga masiva por CSV

Betza publica con Publer (plan Professional o Business, que incluye la carga masiva). Fuente: ayuda oficial de Publer, revisada el 26 de noviembre de 2026:
- https://publer.com/help/en/article/what-csv-template-should-i-use-18qhxcq/
- https://publer.com/help/en/article/how-to-schedule-in-bulk-using-a-csv-file-3yvwt/

## Formato

Columnas, en este orden (el orden importa):

| # | Columna | Qué va |
| --- | --- | --- |
| 1 | Date | Fecha y hora `AAAA/MM/DD HH:MM` en 24 h, en la zona horaria de la cuenta de Publer |
| 2 | Text | El texto completo del post |
| 3 | Link | Vacío (si se pone un enlace, Publer lo prioriza sobre la imagen) |
| 4 | Media URL | Enlaces públicos a las imágenes, separados por comas. Vacío si Betza las adjunta a mano en Publer |
| 5 | Title | Vacío |
| 6 | Label | Etiqueta para ordenar en Publer, por ejemplo `TS semana 2026-12-07` |
| 7 | Alt text(s) | Texto alternativo de cada imagen, separados por `||` |
| 8 | Comment(s) | Vacío (o un primer comentario, solo texto) |
| 9 | Pin board, FB album, or Google category | Vacío |
| 10 | Post subtype | Vacío |
| 11 | CTA | Vacío |
| 12 | Reminder | Vacío |

Los nombres exactos de los encabezados no aparecen escritos en la ayuda; Publer da una plantilla en Google Sheets. La primera vez, Betza compara el CSV con esa plantilla; si algún encabezado no coincide, se corrige en `scripts/publer_csv.py`.

## Reglas

- **Un solo CSV** (`x-instagram.csv`): el post es el mismo en las dos redes. El CSV no tiene columna de red; al subirlo, Betza elige **las dos cuentas** (X e Instagram) y Publer publica el mismo post en ambas.
- Máximo 500 posts por CSV. No mezclar fotos y video en un mismo post.
- Las imágenes tienen que ser **enlaces públicos**, no archivos locales. Si no hay enlaces, deja Media URL vacía y avisa a Betza de que adjunte cada imagen en Publer.
- **Instagram no publica sin imagen.** Cada post lleva **una sola imagen**. Si no hay enlace público, Betza la adjunta en Publer.
- Un post con marcadores sin resolver (`[código]`, `[% descuento]`, capturas pendientes) **no entra en el CSV**. Se lista aparte como pendiente.
- Solo entran los posts que Betza aprobó en el chat.

## Horarios por defecto

Si Betza no da otros, los 3 posts de la semana van **lunes, miércoles y viernes** a las 09:00 (hora de Nueva York), antes de la apertura del mercado. Una promoción con fecha fija va en su día. Confirma la zona horaria de la cuenta de Publer la primera vez.

## Cómo se sube (lo hace Betza)

En Publer: Create → Bulk → subir el CSV → elegir las cuentas de X e Instagram → revisar la vista previa → programar.
