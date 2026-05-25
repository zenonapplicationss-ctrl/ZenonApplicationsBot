import os
import re
import sys
import asyncio
import aiohttp
import json
from .database import load_emojis, save_emojis
from .verify import verify_emojis_batch
from .upload import upload_emoji_async
from .delete import delete_emoji_async


class emojis:
    DB_PATH = "database/emojis/emojis.json"
    ASSETS_PATH = "database/emojis/assets"

    def __init__(self, bot_token: str, app_id: str):
        self.bot_token = bot_token
        self.app_id = app_id
        self.emojis_db = load_emojis()
        self._ensure_emojis_structure()
        # Recarregar após garantir estrutura
        if not self.emojis_db or len(self.emojis_db) == 0:
            self.emojis_db = load_emojis()

    def get(self, name: str) -> str | None:
        return self.emojis_db.get(name)

    def list(self) -> dict:
        return self.emojis_db

    def save(self):
        save_emojis(self.emojis_db)

    def _ensure_emojis_structure(self):
        """Garante que emojis.json tenha a estrutura correta escaneando assets"""
        if not self.emojis_db or len(self.emojis_db) == 0:
            print("[Emojis] emojis.json vazio, escaneando pasta de assets...")
            
            if not os.path.exists(self.ASSETS_PATH):
                print(f"[Emojis] Pasta de assets não encontrada: {self.ASSETS_PATH}")
                return
            
            # Escanear todos os arquivos na pasta de assets
            emoji_files = {}
            try:
                for filename in os.listdir(self.ASSETS_PATH):
                    if filename.endswith(('.png', '.gif')):
                        # Remover extensão para obter o nome do emoji
                        emoji_name = os.path.splitext(filename)[0]
                        emoji_files[emoji_name] = ""
                
                if emoji_files:
                    self.emojis_db = emoji_files
                    self.save()
                    print(f"[Emojis] Estrutura criada com {len(self.emojis_db)} emojis encontrados em assets")
                else:
                    print("[Emojis] Nenhum arquivo de emoji encontrado em assets")
            except Exception as e:
                print(f"[Emojis] Erro ao escanear assets: {e}")

    def validate_name(self, name: str) -> bool:
        return 2 <= len(name) <= 32

    async def _list_guild_emojis_async(self, session: aiohttp.ClientSession):
        url = f"https://discord.com/api/v10/applications/{self.app_id}/emojis"
        headers = {"Authorization": f"Bot {self.bot_token}"}
        async with session.get(url, headers=headers) as response:
            if response.status == 200:
                data = await response.json()
                return data.get("items", [])
        return []

    def emoji_name_exists(self, name: str, guild_emojis: list) -> bool:
        return any(e["name"] == name for e in guild_emojis)

    def get_emoji_id(self, name: str, guild_emojis: list) -> str | None:
        for emoji in guild_emojis:
            if emoji["name"] == name:
                return emoji["id"]
        return None

    async def validate_or_create_async(
        self, session: aiohttp.ClientSession, name: str, guild_emojis: list
    ) -> tuple[str | None, bool]:
        tag = self.emojis_db.get(name, "")
        create = False

        if not tag:
            create = True
        else:
            match = re.search(r"<a?:\w+:(\d+)>", tag)
            emoji_id = match.group(1) if match else None
            if emoji_id:
                # Verificação rápida inline
                verify_results = await verify_emojis_batch(
                    self.app_id, self.bot_token, [emoji_id]
                )
                if not verify_results.get(emoji_id, False):
                    await delete_emoji_async(session, self.app_id, self.bot_token, emoji_id)
                    create = True
                    self.emojis_db[name] = ""
            else:
                create = True

        if create:
            if not self.validate_name(name):
                return None, False

            if self.emoji_name_exists(name, guild_emojis):
                emoji_id = self.get_emoji_id(name, guild_emojis)
                if emoji_id:
                    await delete_emoji_async(
                        session, self.app_id, self.bot_token, emoji_id
                    )

            gif_path = os.path.join(self.ASSETS_PATH, f"{name}.gif")
            png_path = os.path.join(self.ASSETS_PATH, f"{name}.png")
            path = gif_path if os.path.isfile(gif_path) else png_path

            if not os.path.isfile(path):
                return None, False

            try:
                new_id = await upload_emoji_async(
                    session, name, path, self.app_id, self.bot_token
                )
                new_tag = (
                    f"<a:{name}:{new_id}>"
                    if path.endswith(".gif")
                    else f"<:{name}:{new_id}>"
                )
                self.emojis_db[name] = new_tag
                return new_tag, True
            except Exception as e:
                print(f"[Error] Failed to create emoji {name}: {e}")
                return None, False
        return tag, False

    def _set_configured_True(self):
        try:
            path = "database/emojis/emojis_data.json"
            data = {
                "configured": "True",
                "lastToken": self.bot_token
            }
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4, ensure_ascii=False)
            print("[Emojis] emojis_data.json atualizado com sucesso")
        except Exception as e:
            print(f"[Emojis] Falha ao atualizar emojis_data.json: {e}")

    async def sync_all_async(self, progress_callback=None):
        total = len(self.emojis_db)

        print(f"[Emojis] Iniciando sincronização de {total} emojis...")

        connector = aiohttp.TCPConnector(limit=50)
        async with aiohttp.ClientSession(connector=connector) as session:
            # ═══════════════════════════════════════════
            # FASE 1: Deletar TODOS os emojis existentes
            # ═══════════════════════════════════════════
            existing_emojis = await self._list_guild_emojis_async(session)
            print(f"[Emojis] {len(existing_emojis)} emojis encontrados no Discord")

            if existing_emojis:
                print(f"[Emojis] Deletando {len(existing_emojis)} emojis existentes...")
                delete_batch_size = 10
                deleted = 0

                for i in range(0, len(existing_emojis), delete_batch_size):
                    batch = existing_emojis[i : i + delete_batch_size]
                    tasks = []
                    for e in batch:
                        task = asyncio.create_task(
                            delete_emoji_async(session, self.app_id, self.bot_token, e["id"])
                        )
                        tasks.append(task)
                        await asyncio.sleep(0.2)
                    await asyncio.gather(*tasks, return_exceptions=True)
                    deleted += len(batch)
                    print(f"[Emojis] Deletados: {deleted}/{len(existing_emojis)}")

                # Aguardar um breve período para a API processar todas as deleções
                await asyncio.sleep(2)
                print(f"[Emojis] ✅ Todos os {len(existing_emojis)} emojis deletados!")

            # ═══════════════════════════════════════════
            # FASE 2: Criar TODOS os novos emojis
            # ═══════════════════════════════════════════
            print(f"[Emojis] Criando {total} emojis novos...")
            names = list(self.emojis_db.keys())
            upload_batch_size = 10
            success = 0

            for i in range(0, len(names), upload_batch_size):
                batch = names[i : i + upload_batch_size]
                tasks = []
                for name in batch:
                    gif_path = os.path.join(self.ASSETS_PATH, f"{name}.gif")
                    png_path = os.path.join(self.ASSETS_PATH, f"{name}.png")
                    path = gif_path if os.path.isfile(gif_path) else png_path

                    if not os.path.isfile(path):
                        print(f"[Emojis] ⚠️ Arquivo não encontrado para '{name}', pulando...")
                        continue

                    task = asyncio.create_task(
                        self._upload_and_save(session, name, path)
                    )
                    tasks.append(task)
                    await asyncio.sleep(0.2)

                results = await asyncio.gather(*tasks, return_exceptions=True)
                for result in results:
                    if isinstance(result, Exception):
                        print(f"[Emojis] Erro: {result}")
                    elif result:
                        success += 1

                if progress_callback:
                    progress_callback(success, total)

                print(f"[Emojis] Upload: {success}/{total}")

        # Salvar todas as mudanças de uma vez
        self.save()

        print(f"[Emojis] ✅ Sincronização concluída: {success}/{total} emojis criados")

        if success == total:
            self._set_configured_True()
            print("[Emojis] Todos os emojis foram sincronizados com sucesso!")
            print("[Emojis] Reiniciando bot...")
            return os.execv(sys.executable, ["python"] + sys.argv)

        return success, total

    async def _upload_and_save(self, session, name, path):
        """Upload um emoji e salvar o tag no database"""
        new_id = await upload_emoji_async(session, name, path, self.app_id, self.bot_token)
        new_tag = (
            f"<a:{name}:{new_id}>"
            if path.endswith(".gif")
            else f"<:{name}:{new_id}>"
        )
        self.emojis_db[name] = new_tag
        return True

    def sync_all(self, progress_callback=None):
        """Versão síncrona para compatibilidade"""
        return asyncio.run(self.sync_all_async(progress_callback))