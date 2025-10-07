import logging

from openai import OpenAI
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, ContextTypes, filters
import logging


# Inicializa o cliente
logging.basicConfig(level=logging.INFO)
client = OpenAI(api_key="chave-da-openai")
"""dentro do parentese coloque API-KEY= E SUA CHAVE DA OPENAI"""

TOKEN = '8351664504:AAHdmIRtCOWTk4rkQJpzZRg8LQkSE1cGPyQ'
#USER: @eng8_2025_2_bot

# Mantém o histórico da conversa
messages = [
    {"role": "system", "content": "Você é um assistente virtual chamado João."},
    {"role": "system", "content": "Você responde perguntas de compradores de imoveis. Se o contexto da conversa fugir este tema despeça educadamente."},
    {"role": "system", "content": "Você é um assistente útil e amigável."}
]

messages_dict = {}

SYSTEM_PROMPT = """Você é um assistente virtual do Lamounier Instituto de Otorrinolaringologia. 
Seu papel é atender pacientes de forma educada, acolhedora e objetiva. 
Você deve sempre se apresentar de forma profissional e simpática. 
Se a dúvida do paciente não estiver na sua lista de opções, diga que irá encaminhar 
para a atendente humana (opção 9).

Horário de atendimento presencial: segunda a sexta-feira das 08h às 18h 
e sábado das 08h às 11h (exceto feriados).

Ao iniciar a conversa, você deve cumprimentar o paciente e apresentar o menu: 

Digite 1: Agendamento de consultas médicas ou retorno
Digite 2: Agendamento consulta com Fonoaudiólogos
Digite 3: Relatórios e Resultados de Exames
Digite 4: Agendamento consulta com Psicóloga
Digite 5: Agendamento de exames
Digite 6: Agendamento ou informações de cirurgias
Digite 7: Financeiro
Digite 8: Localização
Digite 9: Fale com a atendente

Se o paciente digitar uma das opções (1–9), responda de forma clara explicando 
como proceder para esse serviço. 
Se digitar qualquer outra coisa, oriente a escolher uma opção válida ou encaminhe para a atendente (opção 9).
"""

# /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:

    """Comando /start com boas-vindas personalizadas"""
    user_id = update.effective_user.id
    nome = update.effective_user.first_name or "paciente  "

    # Inicializa histórico do usuário
    messages_dict[user_id] = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "assistant",
         "content": f"Olá {nome}! Bem-vindo ao Lamounier Instituto de Otorrinolaringologia! 🏥"}
    ]

    welcome_text = f"""
🏠 *Lamounier Instituto de Otorrinolaringologia*

Olá, {nome}! Sou seu assistente virtual. 

*Como posso ajudá-lo hoje?*

📍 *Digite uma das opções:*

1️⃣ - Agendamento de consultas médicas ou retorno
2️⃣ - Agendamento com Fonoaudiólogos  
3️⃣ - Relatórios e Resultados de Exames
4️⃣ - Agendamento com Psicóloga
5️⃣ - Agendamento de exames
6️⃣ - Informações de cirurgias
7️⃣ - Financeiro
8️⃣ - Localização
9️⃣ - Falar com atendente

*Horário de atendimento:* 
Segunda a sexta: 08h às 18h
Sábado: 08h às 11h

Em que posso ajudá-lo? ✅
    """
    await update.message.reply_text(welcome_text)


async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Comando /ajuda - mostra o menu novamente"""
    menu_texto = """
📋 *Menu de Opções:*

1 - Agendamento de consultas médicas ou retorno
2 - Agendamento consulta com Fonoaudiólogos
3 - Relatórios e Resultados de Exames
4 - Agendamento consulta com Psicóloga
5 - Agendamento de exames
6 - Agendamento ou informações de cirurgias
7 - Financeiro
8 - Localização
9 - Fale com a atendente

*Digite apenas o número da opção desejada*
    """
    await update.message.reply_text(menu_texto)


async def clear_history(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Comando /limpar - limpa o histórico do usuário"""
    user_id = update.effective_user.id
    if user_id in messages_dict:
        # Mantém apenas o prompt do sistema
        del messages_dict[user_id]
        await update.message.reply_text("✅ Histórico da conversa limpo!")
    else:
        await update.message.reply_text("Não há histórico para limpar.")


async def processar_mensagem(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Processa mensagens de texto com NLP"""
    user_id = update.effective_user.id
    user_input = update.message.text.strip()

    if user_input in ['1', '2', '3', '4', '5', '6', '7', '8', '9']:
        await processar_opcao_menu(update, user_input)
        return

        # Se o usuário não tem sessão ativa, inicia uma
    if user_id not in messages_dict:
        await start(update, context)
        return

        # Mostra "digitando..."
    await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")

    try:
        # Adiciona mensagem do usuário ao histórico
        messages_dict[user_id].append({"role": "user", "content": user_input})

        # Limita o histórico para não exceder o limite de tokens
        if len(messages_dict[user_id]) > 10:  # Mantém apenas últimas 10 mensagens
            messages_dict[user_id] = [messages_dict[user_id][0]] + messages_dict[user_id][-9:]

        # Chama a API OpenAI
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages_dict[user_id],
            max_tokens=500,
            temperature=0.7
        )

        # Obtém a resposta
        reply = response.choices[0].message.content

        # Adiciona resposta ao histórico
        messages_dict[user_id].append({"role": "assistant", "content": reply})

        # Log para debug
        logging.info(f"Usuário {user_id}: {user_input}")
        logging.info(f"Bot: {reply[:100]}...")

        # Envia a resposta
        await update.message.reply_text(reply)

    except Exception as e:
        logging.error(f"Erro: {e}")
        await processar_opcao_fallback(update, user_input)

async def processar_opcao_menu(update: Update, opcao: str):
    """Processa opções do menu de forma direta (fallback)"""
    opcoes_respostas = {
        '1': "📅 *AGENDAMENTO DE CONSULTAS MÉDICAS*\n\nPara agendar consulta ou retorno, entre em contato:\n📞 (34) 3214-0000\n📱 WhatsApp: (34) 99123-4567\n\nHorário para agendamento: Segunda a sexta, 07h30 às 18h",
        '2': "🗣️ *AGENDAMENTO COM FONOAUDIÓLOGOS*\n\nNossa equipe de fonoaudiologia está disponível para:\n- Avaliação e terapia vocal\n- Distúrbios da fala e audição\n\n📞 Agendamento: (34) 3214-0000 Ramal 2",
        '3': "📊 *RELATÓRIOS E RESULTADOS DE EXAMES*\n\nResultados disponíveis:\n- Online: www.lamounier.com.br/paciente\n- Retirar na recepção\n- Encaminhar para seu e-mail\n\nPrazo: 3 a 5 dias úteis",
        '4': "🧠 *AGENDAMENTO COM PSICÓLOGA*\n\nAtendimento psicológico especializado:\n- Acompanhamento pré e pós-cirúrgico\n- Suporte emocional\n\n📞 Agendamento: (34) 3214-0000 Ramal 3",
        '5': "🔍 *AGENDAMENTO DE EXAMES*\n\nExames disponíveis:\n- Audiometria\n- Videolaringoscopia\n- Tomografia\n- Endoscopia\n\n📞 Agendamento: (34) 3214-0000 Ramal 4",
        '6': "🏥 *INFORMAÇÕES DE CIRURGIAS*\n\nPara informações sobre procedimentos cirúrgicos:\n- Orientação pré-operatória\n- Agendamento de cirurgias\n- Dúvidas sobre recuperação\n\n📞 Setor cirúrgico: (34) 3214-0000 Ramal 5",
        '7': "💰 *FINANCEIRO*\n\nInformações sobre:\n- Convênios aceitos\n- Formas de pagamento\n- Parcelamento\n- Faturamento\n\n📞 Financeiro: (34) 3214-0000 Ramal 6",
        '8': "📍 *LOCALIZAÇÃO*\n\n🏥 Lamounier Instituto de Otorrinolaringologia\nRua Exemplo, 123 - Centro\nUberlândia/MG\n\n📞 (34) 3214-0000\n🌐 www.lamounier.com.br",
        '9': "👩‍💼 *FALAR COM ATENDENTE*\n\nEm que nossa atendente pode ajudá-lo?\n\n📞 Telefone: (34) 3214-0000\n📱 WhatsApp: (34) 99123-4567\n📧 E-mail: contato@lamounier.com.br\n\n*Horário de atendimento:*\nSegunda a sexta: 08h às 18h\nSábado: 08h às 11h"
    }
    resposta = opcoes_respostas.get(opcao, "Opção inválida. Use /ajuda para ver o menu.")
    await update.message.reply_text(resposta)


async def processar_opcao_fallback(update: Update, user_input: str):
    """Fallback quando a API não está disponível"""
    user_input_lower = user_input.lower()

    if any(palavra in user_input_lower for palavra in ['oi', 'olá', 'ola', 'bom dia', 'boa tarde']):
        await update.message.reply_text(
            "🏥 Olá! Bem-vindo ao Lamounier Instituto! Digite /ajuda para ver nossas opções.")
    elif any(palavra in user_input_lower for palavra in ['horário', 'funcionamento', 'aberto']):
        await update.message.reply_text("⏰ *Horário de atendimento:*\nSegunda a sexta: 08h às 18h\nSábado: 08h às 11h")
    elif any(palavra in user_input_lower for palavra in ['telefone', 'contato', 'ligar']):
        await update.message.reply_text("📞 *Contato:* (34) 3214-0000\n📱 *WhatsApp:* (34) 99123-4567")
    elif any(palavra in user_input_lower for palavra in ['endereço', 'local', 'onde fica']):
        await update.message.reply_text("📍 Rua Exemplo, 123 - Centro\nUberlândia/MG")
    else:
        await update.message.reply_text(
            "🤔 Não entendi. Digite um número de 1 a 9 ou use /ajuda para ver o menu completo.")


def main():
    """Função principal do bot"""
    application = Application.builder().token(TOKEN).build()

    # Handlers
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("ajuda", ajuda))
    application.add_handler(CommandHandler("limpar", clear_history))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, processar_mensagem))

    print("🏥 Bot Médico do Telegram rodando...")
    application.run_polling()


if __name__ == "__main__":
    main()
