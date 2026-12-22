# Bot SHORT de línea (BingX, solo cripto)

Avisa por Telegram cuando el precio vuelve por primera vez a la línea de atrapados. **No abre órdenes.**

## Instalación en Railway
1. Sube el contenido de esta carpeta a un repositorio privado (incluidos los archivos que empiezan por punto).
2. New Project -> Deploy from GitHub repo.
3. Variables: las de `.env.example`. El token es de un bot creado con @BotFather; usa uno distinto para cada bot.
4. Añade un Volume en `/data` y deja una sola réplica.

Para el chat ID: escribe un mensaje a tu bot y abre `https://api.telegram.org/bot<TOKEN>/getUpdates`.

## Importante (Railway)
Desde el 1-12-2026 Railway **ignora `railway.json`**. El comando de arranque se pone en
Settings -> Deploy -> Custom Start Command: `python main.py`.
Revisa ahí también la política de reinicio.

## Backtest (en tu ordenador)
    pip install -r requirements.txt
    python lineas.py short --top 20 --days 10

Comandos en Telegram: /stats /abiertas /ping
