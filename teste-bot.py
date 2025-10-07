import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
import logging

# Configura logging detalhado
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.DEBUG  # Mude para DEBUG para ver tudo
)

TOKEN = '8351664504:AAHdmIRtCOWTk4rkQJpzZRg8LQkSE1cGPyQ'


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    print("✅ Comando /start recebido!")
    await update.message.reply_text("Bot funcionando! 🎉")


async def main():
    print("🔄 Tentando conectar ao Telegram...")

    try:
        app = Application.builder().token(TOKEN).build()
        app.add_handler(CommandHandler("start", start))

        print("✅ Aplicação construída com sucesso")
        print("🔄 Iniciando polling...")

        await app.initialize()
        await app.start()
        await app.updater.start_polling()

        print("✅ Bot está rodando! Envie /start no Telegram")

        # Mantém o bot rodando
        while True:
            await asyncio.sleep(1)

    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())