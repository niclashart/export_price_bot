import asyncio
import logging

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from backend.config import settings
from backend.services.calculator import calculate
from backend.schemas import CalculateRequest
from backend.db.connection import InventorySession, LocalSession

logger = logging.getLogger(__name__)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Export Price Bot\n\n"
        "Befehle:\n"
        "/calc <SKU> <Anzahl> <Land> – Preis berechnen\n"
        "/help – Hilfe anzeigen"
    )


async def cmd_calc(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) != 3:
        await update.message.reply_text("Usage: /calc <SKU> <Anzahl> <Land>")
        return

    sku, qty_str, country = context.args
    try:
        qty = int(qty_str)
    except ValueError:
        await update.message.reply_text("Anzahl muss eine Zahl sein.")
        return

    req = CalculateRequest(
        product_id=sku,
        quantity=qty,
        destination_country=country.upper(),
    )

    inv_session = InventorySession()
    local_session = LocalSession()
    try:
        result = calculate(req, inv_session, local_session)
    except ValueError as e:
        await update.message.reply_text(f"Fehler: {e}")
        return
    finally:
        inv_session.close()
        local_session.close()

    lines = [
        f"Produkt: {result.product.name} ({result.product.sku})",
        f"Anzahl: {result.packaging.pallets} Paletten ({result.packaging.pallet_type})",
        f"Gewicht: {result.packaging.total_weight_kg} kg",
        f"Volumen: {result.packaging.total_volume_m3} m³",
        "",
        "Versandoptionen:",
    ]
    for opt in result.shipping_options:
        line = f"  {opt.carrier}: {opt.price:.2f} {opt.currency}"
        if opt.transit_days:
            line += f" ({opt.transit_days} Tage)"
        lines.append(line)

    if not result.shipping_options:
        lines.append("  Keine Preise für dieses Ziel gefunden.")

    await update.message.reply_text("\n".join(lines))


def run_bot():
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.warning("TELEGRAM_BOT_TOKEN nicht gesetzt – Bot wird nicht gestartet")
        return

    app = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("calc", cmd_calc))
    app.add_handler(CommandHandler("help", cmd_start))

    logger.info("Telegram Bot gestartet (Polling)")
    app.run_polling()


if __name__ == "__main__":
    run_bot()
