# Publicar directo en X e Instagram por API

Es la forma preferida de publicar: el agente publica en X e Instagram con sus APIs oficiales, sin navegador. Script: `scripts/publicar_api.py`. Ninguna de las dos APIs programa posts: el script publica en el momento en que se ejecuta.

Costo (revisado el 27 de noviembre de 2026): X cobra por uso (US$0.015 por post, o US$0.20 si el texto lleva un enlace); Instagram no publica ningún precio.

## Reglas

- **Un sí por publicación y por red.** Antes de ejecutar con `--confirmo`, pregunta a Betza: "¿Publico ahora en X como @usuario?" y, aparte, lo mismo para Instagram. Sin `--confirmo` el script solo simula.
- Corre primero `python scripts/publicar_api.py check` y comprueba que la cuenta que muestra para cada red es la que Betza autorizó. Si no coincide, detente.
- Solo posts aprobados, con su única imagen, sin marcadores sin resolver.
- Las claves viven solo en variables de entorno. Nunca las pidas en el chat, nunca las escribas en archivos del repositorio y nunca las muestres.

## Cómo publicar un post

1. Arma `post.json` con `text` (el texto aprobado), `image` (el PNG o JPG local, para X), `image_url_jpg` (la dirección pública del JPEG, para Instagram) y `alt_text`.
2. Simula: `python scripts/publicar_api.py publish post.json --red ambas`.
3. Pregunta a Betza por cada red. Con su sí: `python scripts/publicar_api.py publish post.json --red x --confirmo` y luego `--red ig --confirmo`.
4. Anota en el lote el enlace de X y el id de Instagram que devuelve el script.

## La imagen de Instagram necesita una dirección pública

La API de Instagram descarga la imagen desde internet y solo acepta **JPEG** (máximo 8 MB, formato entre 4:5 y 1.91:1). El script de imágenes ya exporta un `.jpg` junto a cada `.png`. Ese JPEG tiene que estar en una dirección pública `https://` antes de publicar. Se aloja en el repositorio **público** de GitHub `betzaidab/tradersync-social-images` (en la computadora: `D:/tradersync-social-images`), solo con imágenes ya aprobadas:

1. Copia el JPEG aprobado como `<lunes de la semana>/<día>.jpg` (por ejemplo `2026-11-30/miercoles.jpg`).
2. `git add`, `git commit` y `git push` en esa carpeta.
3. La dirección queda así: `https://raw.githubusercontent.com/betzaidab/tradersync-social-images/main/2026-11-30/miercoles.jpg`. Comprueba que responde 200 antes de publicar.

No subas a ese repositorio nada que no esté aprobado para publicarse: todo lo que entra es visible para cualquiera.

## Configuración inicial (una sola vez, la hace Betza)

### X
1. Entrar a console.x.com con la cuenta de X que va a publicar, crear la cuenta de desarrollador y aceptar el acuerdo.
2. Crear una app y describir su uso (publicar el contenido de la propia marca).
3. En la app, dar permisos de **Read and Write**.
4. Generar las claves: API Key y Secret de la app, y Access Token y Secret de la cuenta.
5. Cargar créditos (es pago por uso).
6. Guardar las cuatro claves como variables de entorno: `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_TOKEN_SECRET`.

### Instagram
1. Pasar la cuenta de Instagram a **profesional** (Empresa o Creador) en la configuración de Instagram.
2. En developers.facebook.com, crear una app de tipo **Business**, caso de uso "Other", y agregar el producto **Instagram → API setup with Instagram login**.
3. Agregar la cuenta de Instagram a la app con un rol (por ejemplo, Instagram tester) y aceptar la invitación desde Instagram.
4. Generar el token en el panel de la app ("Generate token"). Dura 60 días.
5. Guardarlo como `IG_ACCESS_TOKEN`. La app se queda en **modo desarrollo**: según Meta, si solo la usan personas con rol en la app, no hace falta App Review ni verificación de empresa.
6. Renovar el token antes de que pasen 60 días: `python scripts/publicar_api.py ig-refresh`.

### Guardar las claves en Windows (lo hace Betza en su terminal)
Una variable por comando, pegando su valor donde dice `<valor>`, en PowerShell:
`[Environment]::SetEnvironmentVariable("X_API_KEY", "<valor>", "User")`
Después, cerrar y volver a abrir Claude Code para que las lea. En la nube, se cargan como variables del entorno en la configuración del entorno de claude.ai/code.
