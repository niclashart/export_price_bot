import asyncio
import logging

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from backend.config import settings
from backend.schemas import PackageDimensions, ShipmentRequest
from backend.services.calculator import calculate, calculate_shipment
from backend.schemas import CalculateRequest
from backend.db.connection import InventorySession, LocalSession

logger = logging.getLogger(__name__)


async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Export Price Bot\n\n"
        "Befehle:\n"
        "/quote <Land> <LxWxH> <kg> [Anzahl] [UN-Nr] – Versandquote\n"
        "/calc <SKU> <Anzahl> <Land> – Preis berechnen (SKU-basiert)\n"
        "/help – Hilfe anzeigen"
    )


async def cmd_quote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if len(context.args) < 3:
        await update.message.reply_text(
            "Usage: /quote <Land> <LxWxH> <kg_pro_Paket> [Anzahl] [UN-Nr]\n"
            "Bsp: /quote CV 120x80x160 205 9 UN3481"
        )
        return

    country = context.args[0].upper()
    dims = context.args[1].split("x")
    try:
        weight = float(context.args[2])
    except ValueError:
        await update.message.reply_text("Gewicht muss eine Zahl sein.")
        return

    quantity = 1
    un_number = None
    if len(context.args) > 3:
        try:
            quantity = int(context.args[3])
        except ValueError:
            await update.message.reply_text("Anzahl muss eine Zahl sein.")
            return
    if len(context.args) > 4:
        un_number = context.args[4].upper()

    if len(dims) != 3:
        await update.message.reply_text("Format: LxWxH (z.B. 120x80x160)")
        return

    try:
        l, w, h = float(dims[0]), float(dims[1]), float(dims[2])
    except ValueError:
        await update.message.reply_text("Abmessungen müssen Zahlen sein.")
        return

    req = ShipmentRequest(
        packages=[PackageDimensions(
            length_cm=l, width_cm=w, height_cm=h,
            actual_weight_kg=weight, quantity=quantity,
        )],
        destination_country=country,
        un_number=un_number,
    )

    local_session = LocalSession()
    try:
        result = calculate_shipment(req, local_session)
    except Exception as e:
        await update.message.reply_text(f"Fehler: {e}")
        return
    finally:
        local_session.close()

    lines = [
        f"Sendung: {result.package_count} Paket(e)",
        f"Tatsaechl. Gewicht: {result.total_actual_weight_kg} kg",
        f"Volumengewicht: {result.volumetric_weight_kg} kg",
        f"Abrechnungsgewicht: {result.chargeable_weight_kg} kg",
        f"Volumen: {result.total_volume_m3} m\u00b3",
    ]
    if result.un_number:
        lines.append(f"Gefahrgut: {result.un_number}")
    lines.append(f"Incoterm: {result.incoterm}")
    lines.append("")
    lines.append("Versandoptionen:")
    for opt in result.shipping_options:
        line = f"  {opt.carrier}: {opt.price:.2f} {opt.currency}"
        if opt.transit_days:
            line += f" ({opt.transit_days} Tage)"
        lines.append(line)

    if not result.shipping_options:
        lines.append("  Keine Preise fuer dieses Ziel gefunden.")

    await update.message.reply_text("\n".join(lines))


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
        f"Abrechnungsgewicht: {result.chargeable_weight_kg} kg" if result.chargeable_weight_kg else "",
        f"Volumen: {result.packaging.total_volume_m3} m\u00b3",
        "",
        "Versandoptionen:",
    ]
    for opt in result.shipping_options:
        line = f"  {opt.carrier}: {opt.price:.2f} {opt.currency}"
        if opt.transit_days:
            line += f" ({opt.transit_days} Tage)"
        lines.append(line)

    if not result.shipping_options:
        lines.append("  Keine Preise fuer dieses Ziel gefunden.")

    await update.message.reply_text("\n".join(lines))


def run_bot():
    if not settings.TELEGRAM_BOT_TOKEN:
        logger.warning("TELEGRAM_BOT_TOKEN nicht gesetzt – Bot wird nicht gestartet")
        return

    app = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", cmd_start))
    app.add_handler(CommandHandler("quote", cmd_quote))
    app.add_handler(CommandHandler("calc", cmd_calc))
    app.add_handler(CommandHandler("help", cmd_start))

    logger.info("Telegram Bot gestartet (Polling)")
    app.run_polling()


if __name__ == "__main__":
    run_bot()
