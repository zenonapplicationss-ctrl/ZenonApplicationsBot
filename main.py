import sys
import os
import signal
import asyncio

# Fix para usar disnake local caso necessário
# Se você copiou a pasta disnake/ para o projeto, isso garante que ela seja usada
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import core
from functions.emojis import emojis
from functions.database import database
from functions.utils import utils
from functions.emoji import init_on_startup
from core.server_protection import apply_server_protection

bot, token, id = core.create_bot()

database.initialize_database_if_needed()
database.verify_and_create_missing_documents()

init_on_startup(token, id)

# Proteção de servidor
apply_server_protection(bot)

###########################################################

bot.load_extension("modules")
bot.load_extension("commands")
bot.load_extension("events")
bot.load_extension("tasks")

_shutting_down = False

async def shutdown(signal_type=None):
    """Graceful shutdown handler"""
    global _shutting_down
    if _shutting_down:
        return
    _shutting_down = True

    print(f"\n🛑 Encerrando bot gracefully...")
    
    try:
        # Fechar WebSocket do Cloud
        from connections import get_manager
        ws_manager = get_manager()
        if ws_manager:
            print("🔌 Fechando conexão Cloud WebSocket...")
            await ws_manager.disconnect()
    except Exception as e:
        print(f"⚠️ Erro ao fechar Cloud WebSocket: {e}")
    
    try:
        # Fechar WebSocket de Pagamentos
        from functions.payments.websocket_client import stop_ws_client
        print("🔌 Fechando conexão Payment WebSocket...")
        await stop_ws_client()
    except Exception as e:
        print(f"⚠️ Erro ao fechar Payment WebSocket: {e}")
    
    try:
        # Fechar sessão HTTP do PaymentAPIClient
        from functions.payments.api_client import _api_client
        if _api_client:
            print("🔌 Fechando sessão Payment API Client...")
            await _api_client.close()
    except Exception as e:
        print(f"⚠️ Erro ao fechar Payment API Client: {e}")
    
    try:
        # Fechar bot (isso fecha o loop internamente)
        # Suprimir warnings de "Unclosed client session" do aiohttp durante shutdown
        import logging
        logging.getLogger('asyncio').setLevel(logging.CRITICAL)
        
        # Redirecionar stderr temporariamente para suprimir prints diretos do aiohttp
        import io
        original_stderr = sys.stderr
        sys.stderr = io.StringIO()
        
        print("🤖 Fechando bot...")
        await bot.close()
        
        # Restaurar stderr
        sys.stderr = original_stderr
    except Exception as e:
        sys.stderr = original_stderr if 'original_stderr' in dir() else sys.__stderr__
        print(f"⚠️ Erro ao fechar bot: {e}")
    
    print("✅ Bot encerrado com sucesso!")
    # Sair limpo sem deixar o GC tentar fechar sessions com loop fechado
    os._exit(0)

def handle_signal(sig, frame):
    """Handle Ctrl+C signal"""
    print(f"\n⚠️ Sinal recebido: {sig}")
    try:
        loop = asyncio.get_running_loop()
        loop.create_task(shutdown(sig))
    except RuntimeError:
        # Sem loop rodando, executar sync
        print("🛑 Forçando encerramento...")
        os._exit(0)

if __name__ == "__main__":
    # Registrar handlers de sinal
    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)
    
    core.change_bio()
    core.enable_intents(token, id)
    
    try:
        bot.run(token)
    except KeyboardInterrupt:
        print("\n⚠️ KeyboardInterrupt detectado")
        # Tentar shutdown limpo
        try:
            loop = asyncio.get_event_loop()
            if not loop.is_closed():
                loop.run_until_complete(shutdown())
        except Exception:
            pass
        os._exit(0)