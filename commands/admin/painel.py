import disnake
from disnake.ext import commands

from datetime import datetime
from functions.emoji import emoji
from functions.database import database as db
from functions.perms import perms
from functions.message import message, embed_message
from functions.utils import utils
from functions.plan import should_enable_panel_button
from functions.user_permissions import user_permissions

class PainelCommand(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
    
    def _can_user_access_panel(self, user_id: str, panel_id: str) -> bool:
        """Verifica se um usuário pode acessar um painel específico"""
        # Owner sempre pode acessar tudo
        if str(user_id) == perms.get_owner_id():
            return True
        
        # Verificar se usuário tem permissão geral
        if str(user_id) not in perms.get_all_users():
            return False
        
        # Verificar permissões específicas do painel
        return user_permissions.can_access_panel(str(user_id), panel_id)

    def _get_salutation(self) -> str:
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "bom dia! ☀️"
        elif 12 <= hour < 18:
            return "boa tarde! 🌞"
        else:
            return "boa noite! 🌙"

    def PainelComponents(self, inter: disnake.MessageInteraction, primary_color_hex: str = None, button_states: dict = None) -> list[disnake.ui.Container]:
        container_kwargs = {}
        if primary_color_hex:
            primary_color = int(primary_color_hex.replace("#", ""), 16)
            container_kwargs["accent_colour"] = disnake.Colour(primary_color)

        # Usar estados pré-calculados dos botões se fornecidos
        if button_states is None:
            button_states = {
                "loja": should_enable_panel_button("loja"),
                "ticket": should_enable_panel_button("ticket"),
                "cloud": should_enable_panel_button("cloud"),
                "personalizacao": should_enable_panel_button("personalizacao"),
                "automacoes": should_enable_panel_button("automacoes"),
                "protection": should_enable_panel_button("protection"),
                "sorteios": should_enable_panel_button("sorteios"),
                "configuracoes": should_enable_panel_button("configuracoes"),
            }

        # Verificar modo de exibição do painel
        panel_mode_config = db.get_document("custom_panel_mode") or {}
        panel_mode = panel_mode_config.get("mode", "buttons")

        if panel_mode == "select":
            # Modo Select Menu
            select_options = []
            if button_states["loja"]:
                select_options.append(disnake.SelectOption(label="Gerenciar Loja", value="Painel_Loja", emoji=emoji.cart, description="Configure sua loja"))
            if button_states["ticket"]:
                select_options.append(disnake.SelectOption(label="Gerenciar Ticket", value="Painel_Ticket", emoji=emoji.ticket, description="Configure o sistema de tickets"))
            if button_states["cloud"]:
                select_options.append(disnake.SelectOption(label="ZenonCloud", value="Painel_Cloud", emoji=emoji.cloud, description="Acesse o Zen Cloud"))
            if button_states["ticket"]:
                select_options.append(disnake.SelectOption(label="Rendimentos Zen", value="Painel_Rendimentos", emoji=emoji.chart, description="Veja seus rendimentos"))
            if button_states["personalizacao"]:
                select_options.append(disnake.SelectOption(label="Themes", value="Painel_Personalizacao", emoji=emoji.wand, description="Personalize o bot"))
            if button_states["automacoes"]:
                select_options.append(disnake.SelectOption(label="Automações", value="Painel_Automacoes", emoji=emoji.reload, description="Configure automações"))
            if button_states["protection"]:
                select_options.append(disnake.SelectOption(label="Proteção Do Cliente", value="Painel_Protection", emoji=emoji.shield, description="Configure proteções"))
            if button_states["sorteios"]:
                select_options.append(disnake.SelectOption(label="Giveaways", value="Painel_Giveaways", emoji=emoji.giveaway, description="Gerencie sorteios"))
            if button_states["configuracoes"]:
                select_options.append(disnake.SelectOption(label="Configurações", value="Painel_Configuracoes", emoji=emoji.config, description="Configurações gerais"))

            return [
                disnake.ui.Container(
disnake.ui.MediaGallery(
disnake.MediaGalleryItem(
"https://i.imgur.com/Nm8poHE.png"
)
),

disnake.ui.Separator(spacing=disnake.SeparatorSpacing.small),  

disnake.ui.TextDisplay(f"# {emoji.z0}{emoji.z1}{emoji.z2}{emoji.z3}{emoji.z4}{emoji.z5}{emoji.z6}{emoji.z7}\nOlá senhor(a) **{inter.user.name}**, {self._get_salutation()} \n-# Aqui você pode **configurar** e **personalizar** as funcionalidades do seu **Zenon Pro**."),
                    disnake.ui.Separator(spacing=disnake.SeparatorSpacing.small),
                    disnake.ui.ActionRow(
                        disnake.ui.StringSelect(
                            placeholder="Selecione uma opção do painel",
                            custom_id="Painel_Select",
                            options=select_options if select_options else [
                                disnake.SelectOption(label="Nenhuma opção disponível", value="none", emoji=emoji.wrong)
                            ]
                        )
                    ),
                    **container_kwargs,
                ),
            ]
        else:
            # Modo Botões (padrão)
            return [
                disnake.ui.Container(
disnake.ui.MediaGallery(
disnake.MediaGalleryItem(
"https://i.imgur.com/Nm8poHE.png"
)
),

disnake.ui.Separator(spacing=disnake.SeparatorSpacing.small),  

disnake.ui.TextDisplay(f"# {emoji.z0}{emoji.z1}{emoji.z2}{emoji.z3}{emoji.z4}{emoji.z5}{emoji.z6}{emoji.z7}\nOlá senhor(a) **{inter.user.name}**, {self._get_salutation()} \n-# Aqui você pode **configurar** e **personalizar** as funcionalidades do seu **Zenon Pro**."),
                    disnake.ui.Separator(spacing=disnake.SeparatorSpacing.small),
                    disnake.ui.ActionRow(
                        disnake.ui.Button(label="Gerenciar Loja", style=disnake.ButtonStyle.grey, emoji=emoji.cart, custom_id="Painel_Loja", disabled=not button_states["loja"]),
                        disnake.ui.Button(label="Gerenciar Ticket", style=disnake.ButtonStyle.grey, emoji=emoji.ticket, custom_id="Painel_Ticket", disabled=not button_states["ticket"]),
                        disnake.ui.Button(label="ZenonCloud", style=disnake.ButtonStyle.grey, emoji=emoji.cloud, custom_id="Painel_Cloud", disabled=not button_states["cloud"]),
                    ),
                    disnake.ui.ActionRow(
                        disnake.ui.Button(label="Rendimentos Zen", style=disnake.ButtonStyle.grey, emoji=emoji.chart, custom_id="Painel_Rendimentos", disabled=not button_states["ticket"]),
                        disnake.ui.Button(label="Themes", style=disnake.ButtonStyle.grey, emoji=emoji.wand, custom_id="Painel_Personalizacao", disabled=not button_states["personalizacao"]),
                        disnake.ui.Button(label="Automações", style=disnake.ButtonStyle.grey, emoji=emoji.reload, custom_id="Painel_Automacoes", disabled=not button_states["automacoes"]),
                    ),
                    disnake.ui.ActionRow(
                        disnake.ui.Button(label="Proteção Do Cliente", style=disnake.ButtonStyle.grey, emoji=emoji.shield, custom_id="Painel_Protection", disabled=not button_states["protection"]),
                        disnake.ui.Button(label="Giveaways", style=disnake.ButtonStyle.grey, emoji=emoji.giveaway, custom_id="Painel_Sorteios", disabled=not button_states["sorteios"]),
                        disnake.ui.Button(label="Configurações", style=disnake.ButtonStyle.grey, emoji=emoji.config, custom_id="Painel_Configuracoes", disabled=not button_states["configuracoes"]),
                    ),
                    **container_kwargs,
                ),
                # disnake.ui.ActionRow(
                #     disnake.ui.Button(label="Acesse a Dashboard", style=disnake.ButtonStyle.grey, url="https://zenityapplications.com.br"),
                # )
            ]

    def PainelEmbed(self, inter: disnake.MessageInteraction, primary_color_hex: str = None, button_states: dict = None):
        embed = disnake.Embed(
            title=f"Painel",
            description=f"Olá senhor(a) **{inter.user.name}**, {self._get_salutation()} \n-# Aqui você pode **configurar** e **personalizar** as funcionalidades do seu **Zenon Pro**.",
        )
        if primary_color_hex:
            primary_color = int(primary_color_hex.replace("#", ""), 16)
            embed.color = primary_color
        
        # Usar estados pré-calculados dos botões se fornecidos
        if button_states is None:
            button_states = {
                "loja": should_enable_panel_button("loja"),
                "ticket": should_enable_panel_button("ticket"),
                "cloud": should_enable_panel_button("cloud"),
                "personalizacao": should_enable_panel_button("personalizacao"),
                "automacoes": should_enable_panel_button("automacoes"),
                "protection": should_enable_panel_button("protection"),
                "sorteios": should_enable_panel_button("sorteios"),
                "configuracoes": should_enable_panel_button("configuracoes"),
            }
        
        # Verificar modo de exibição do painel
        panel_mode_config = db.get_document("custom_panel_mode") or {}
        panel_mode = panel_mode_config.get("mode", "buttons")

        if panel_mode == "select":
            # Modo Select Menu
            select_options = []
            if button_states["loja"]:
                select_options.append(disnake.SelectOption(label="Gerenciar Loja", value="Painel_Loja", emoji=emoji.cart, description="Configure sua loja"))
            if button_states["ticket"]:
                select_options.append(disnake.SelectOption(label="Gerenciar Ticket", value="Painel_Ticket", emoji=emoji.ticket, description="Configure o sistema de tickets"))
            if button_states["cloud"]:
                select_options.append(disnake.SelectOption(label="Zen Cloud", value="Painel_Cloud", emoji=emoji.cloud, description="Acesse o ZenonCloud"))
            if button_states["ticket"]:
                select_options.append(disnake.SelectOption(label="Rendimentos Zen", value="Painel_Rendimentos", emoji=emoji.chart, description="Veja seus rendimentos"))
            if button_states["personalizacao"]:
                select_options.append(disnake.SelectOption(label="Themes", value="Painel_Personalizacao", emoji=emoji.wand, description="Personalize o bot"))
            if button_states["automacoes"]:
                select_options.append(disnake.SelectOption(label="Automações", value="Painel_Automacoes", emoji=emoji.reload, description="Configure automações"))
            if button_states["protection"]:
                select_options.append(disnake.SelectOption(label="Proteção Do Cliente", value="Painel_Protection", emoji=emoji.shield, description="Configure proteções"))
            if button_states["sorteios"]:
                select_options.append(disnake.SelectOption(label="Giveaways", value="Painel_Giveaways", emoji=emoji.giveaway, description="Gerencie sorteios"))
            if button_states["configuracoes"]:
                select_options.append(disnake.SelectOption(label="Configurações", value="Painel_Configuracoes", emoji=emoji.config, description="Configurações gerais"))

            components = [
                disnake.ui.ActionRow(
                    disnake.ui.StringSelect(
                        placeholder="Selecione uma opção do painel",
                        custom_id="Painel_Select",
                        options=select_options if select_options else [
                            disnake.SelectOption(label="Nenhuma opção disponível", value="none", emoji=emoji.wrong)
                        ]
                    )
                )
            ]
        else:
            # Modo Botões (padrão)
            components = [
                disnake.ui.ActionRow(
                        disnake.ui.Button(label="Gerenciar Loja", style=disnake.ButtonStyle.grey, emoji=emoji.cart, custom_id="Painel_Loja", disabled=not button_states["loja"]),
                        disnake.ui.Button(label="Gerenciar Ticket", style=disnake.ButtonStyle.grey, emoji=emoji.ticket, custom_id="Painel_Ticket", disabled=not button_states["ticket"]),
                        disnake.ui.Button(label="ZenonCloud", style=disnake.ButtonStyle.grey, emoji=emoji.cloud, custom_id="Painel_Cloud", disabled=not button_states["cloud"]),
                    ),
                    disnake.ui.ActionRow(
                        disnake.ui.Button(label="Rendimentos Zen", style=disnake.ButtonStyle.grey, emoji=emoji.chart, custom_id="Painel_Rendimentos", disabled=not button_states["ticket"]),
                        disnake.ui.Button(label="Themes", style=disnake.ButtonStyle.grey, emoji=emoji.wand, custom_id="Painel_Personalizacao", disabled=not button_states["personalizacao"]),
                        disnake.ui.Button(label="Automações", style=disnake.ButtonStyle.grey, emoji=emoji.reload, custom_id="Painel_Automacoes", disabled=not button_states["automacoes"]),
                    ),
                    disnake.ui.ActionRow(
                        disnake.ui.Button(label="Proteção Do Cliente", style=disnake.ButtonStyle.grey, emoji=emoji.shield, custom_id="Painel_Protection", disabled=not button_states["protection"]),
                        disnake.ui.Button(label="Giveaways", style=disnake.ButtonStyle.grey, emoji=emoji.giveaway, custom_id="Painel_Sorteios", disabled=not button_states["sorteios"]),
                        disnake.ui.Button(label="Configurações", style=disnake.ButtonStyle.grey, emoji=emoji.config, custom_id="Painel_Configuracoes", disabled=not button_states["configuracoes"]),
                )
            ]
        
        # embed.set_footer(text=inter.guild.name, icon_url=inter.guild.icon.url if inter.guild.icon else None)
        return embed, components

    @commands.slash_command(
        name="botconfig",
        description="Abre o painel de controle do bot.",
        guild_ids=[utils.obter_server_principal()],
    )
    async def painel(self, inter: disnake.ApplicationCommandInteraction):
        # Buscar dados do banco uma única vez
        mode_data = db.get_document("custom_mode")
        mode = mode_data.get("mode") if mode_data else "components"
        
        colors = db.get_document("custom_colors")
        primary_color_hex = colors.get("primary") if colors else None

        if mode == "embed":
            await embed_message.wait(inter, send=True)
        else:
            await message.wait(inter, send=True)

        if not await perms.check(inter.user.id):
            if mode == "embed":
                await embed_message.error(inter, "Você não tem permissão para usar este comando", send=False)
            else:
                await message.error(inter, "Você não tem permissão para usar este comando", send=False)
            return

        # Pré-calcular estados dos botões uma única vez
        button_states = {
            "loja": should_enable_panel_button("loja"),
            "ticket": should_enable_panel_button("ticket"),
            "cloud": should_enable_panel_button("cloud"),
            "personalizacao": should_enable_panel_button("personalizacao"),
            "automacoes": should_enable_panel_button("automacoes"),
            "protection": should_enable_panel_button("protection"),
            "sorteios": should_enable_panel_button("sorteios"),
            "configuracoes": should_enable_panel_button("configuracoes"),
        }

        if mode == "embed":
            embed, components = self.PainelEmbed(inter, primary_color_hex, button_states)
            await inter.edit_original_response(content=None, embed=embed, components=components)
        else:
            await inter.edit_original_response(
                components=self.PainelComponents(inter, primary_color_hex, button_states),
            )

    @commands.Cog.listener("on_button_click")
    async def Painel_Button_Listener(self, inter: disnake.MessageInteraction):
        if not inter.component.custom_id.startswith("Painel"):
            return
        
        # Verificar permissão para acessar o painel específico
        panel_id = inter.component.custom_id
        if panel_id != "PainelInicial" and not self._can_user_access_panel(inter.user.id, panel_id):
            await inter.response.send_message(
                f"{emoji.wrong} Você não tem permissão para acessar este painel.",
                ephemeral=True
            )
            return

        if inter.component.custom_id == "PainelInicial":
            # Buscar dados do banco uma única vez
            mode_data = db.get_document("custom_mode")
            mode = mode_data.get("mode") if mode_data else "components"
            
            colors = db.get_document("custom_colors")
            primary_color_hex = colors.get("primary") if colors else None

            if mode == "embed":
                await embed_message.wait(inter)
            else:
                await message.wait(inter)

            # Pré-calcular estados dos botões uma única vez
            button_states = {
                "loja": should_enable_panel_button("loja"),
                "ticket": should_enable_panel_button("ticket"),
                "cloud": should_enable_panel_button("cloud"),
                "personalizacao": should_enable_panel_button("personalizacao"),
                "automacoes": should_enable_panel_button("automacoes"),
                "protection": should_enable_panel_button("protection"),
                "sorteios": should_enable_panel_button("sorteios"),
                "configuracoes": should_enable_panel_button("configuracoes"),
            }

            if mode == "embed":
                embed, components = self.PainelEmbed(inter, primary_color_hex, button_states)
                await inter.edit_original_message(content=None, embed=embed, components=components)
            else:
                await inter.edit_original_message(
                    components=self.PainelComponents(inter, primary_color_hex, button_states),
                )
        elif inter.component.custom_id == "Painel_Protection":
            # Verificar se é owner
            config = db.obter("config.json")
            owner_id = config.get("bot", {}).get("owner")
            
            if str(inter.user.id) != str(owner_id):
                await inter.response.send_message(
                    f"{emoji.wrong} Apenas o dono do bot pode acessar esta funcionalidade.",
                    ephemeral=True
                )
                return
            
            protection_cog = self.bot.get_cog("ProtectionCog")
            if protection_cog:
                await protection_cog.display_protection_panel(inter)
        elif inter.component.custom_id == "Painel_Automacoes":
            automations_cog = self.bot.get_cog("AutomationModulesCog")
            if automations_cog:
                await automations_cog.display_automations_panel(inter)
        elif inter.component.custom_id == "Painel_Ticket":
            ticket_cog = self.bot.get_cog("TicketConfigCog")
            if ticket_cog:
                await ticket_cog.display_ticket_panel(inter)
        elif inter.component.custom_id == "Painel_Sorteios":
            giveaways_cog = self.bot.get_cog("Giveaways")
            if giveaways_cog:
                await giveaways_cog.display_giveaways_panel(inter)
        elif inter.component.custom_id == "Painel_Cloud":
            # Verificar se é o owner
            config = db.obter("config.json") or {}
            owner_id = config.get("bot", {}).get("owner")
            
            if str(inter.user.id) != str(owner_id):
                await inter.response.send_message(
                    f"{emoji.wrong} Apenas o dono do bot pode acessar esta funcionalidade.",
                    ephemeral=True
                )
                return
            
            cloud_cog = self.bot.get_cog("Cloud")
            if cloud_cog:
                await cloud_cog.display_cloud_panel(inter)
        elif inter.component.custom_id == "Painel_Rendimentos":
            rendimentos_cog = self.bot.get_cog("RendimentosSystem")
            if rendimentos_cog:
                # Buscar dados do banco uma única vez
                mode_data = db.get_document("custom_mode")
                mode = mode_data.get("mode") if mode_data else "components"
                
                if mode == "embed":
                    await embed_message.wait(inter)
                else:
                    await message.wait(inter)
                
                panel_data = rendimentos_cog.panel(inter)
                if mode == "embed":
                    embed, components = panel_data
                    await inter.edit_original_message(content=None, embed=embed, components=components)
                else:
                    await inter.edit_original_message(**panel_data)

    @commands.Cog.listener("on_dropdown")
    async def Painel_Dropdown_Listener(self, inter: disnake.MessageInteraction):
        if inter.component.custom_id == "Painel_Select":
            choice = inter.values[0]
            
            if choice == "none":
                return
            
            # Verificar permissão para acessar o painel específico
            if not self._can_user_access_panel(inter.user.id, choice):
                await inter.response.send_message(
                    f"{emoji.wrong} Você não tem permissão para acessar este painel.",
                    ephemeral=True
                )
                return
            
            # Processar cada opção diretamente
            if choice == "Painel_Loja":
                loja_cog = self.bot.get_cog("Loja")
                if loja_cog:
                    mode = db.get_document("custom_mode").get("mode")
                    msg_handler = embed_message if mode == "embed" else message
                    await msg_handler.wait(inter, send=False)

                    panel_data = loja_cog.panel(inter)
                    if "embed" in panel_data:
                        await inter.edit_original_message(content=None, **panel_data)
                    else:
                        await inter.edit_original_message(**panel_data, flags=disnake.MessageFlags(is_components_v2=True))
            
            elif choice == "Painel_Ticket":
                ticket_cog = self.bot.get_cog("TicketConfigCog")
                if ticket_cog:
                    await ticket_cog.display_ticket_panel(inter)
            
            elif choice == "Painel_Cloud":
                # Verificar se é o owner
                config = db.obter("config.json") or {}
                owner_id = config.get("bot", {}).get("owner")
                
                if str(inter.user.id) != str(owner_id):
                    await inter.response.send_message(
                        f"{emoji.wrong} Apenas o dono do bot pode acessar esta funcionalidade.",
                        ephemeral=True
                    )
                    return
                
                cloud_cog = self.bot.get_cog("Cloud")
                if cloud_cog:
                    await cloud_cog.display_cloud_panel(inter)
            
            elif choice == "Painel_Rendimentos":
                rendimentos_cog = self.bot.get_cog("RendimentosSystem")
                if rendimentos_cog:
                    mode_data = db.get_document("custom_mode")
                    mode = mode_data.get("mode") if mode_data else "components"
                    
                    if mode == "embed":
                        await embed_message.wait(inter)
                    else:
                        await message.wait(inter)
                    
                    panel_data = rendimentos_cog.panel(inter)
                    if mode == "embed":
                        embed, components = panel_data
                        await inter.edit_original_message(content=None, embed=embed, components=components)
                    else:
                        await inter.edit_original_message(**panel_data)
            
            elif choice == "Painel_Personalizacao":
                personalizacao_cog = self.bot.get_cog("Personalizacao")
                if personalizacao_cog:
                    mode_data = db.get_document("custom_mode")
                    mode = mode_data.get("mode") if mode_data else "components"
                    
                    if mode == "embed":
                        await embed_message.wait(inter, send=False)
                        embed, components = personalizacao_cog.personalizacao_embed(inter)
                        await inter.edit_original_message(content=None, embed=embed, components=components)
                    else:
                        await message.wait(inter, send=False)
                        await inter.edit_original_message(components=personalizacao_cog.personalizacao_components(inter))
            
            elif choice == "Painel_Automacoes":
                automations_cog = self.bot.get_cog("AutomationModulesCog")
                if automations_cog:
                    await automations_cog.display_automations_panel(inter)
            
            elif choice == "Painel_Protection":
                # Verificar se é owner
                config = db.obter("config.json")
                owner_id = config.get("bot", {}).get("owner")
                
                if str(inter.user.id) != str(owner_id):
                    await inter.response.send_message(
                        f"{emoji.wrong} Apenas o dono do bot pode acessar esta funcionalidade.",
                        ephemeral=True
                    )
                    return
                
                protection_cog = self.bot.get_cog("ProtectionCog")
                if protection_cog:
                    await protection_cog.display_protection_panel(inter)
            
            elif choice == "Painel_Giveaways":
                giveaways_cog = self.bot.get_cog("Giveaways")
                if giveaways_cog:
                    await giveaways_cog.display_giveaways_panel(inter)
            
            elif choice == "Painel_Configuracoes":
                settings_cog = self.bot.get_cog("Settings")
                if settings_cog:
                    mode = db.get_document("custom_mode").get("mode")
                    
                    if mode == "embed":
                        await embed_message.wait(inter, send=False)
                        embed, components = settings_cog.settings_embed(inter)
                        await inter.edit_original_message(content=None, embed=embed, components=components)
                    else:
                        await message.wait(inter, send=False)
                        components = settings_cog.settings_components(inter)
                        await inter.edit_original_message(components=components, flags=disnake.MessageFlags(is_components_v2=True))

def setup(bot: commands.Bot):
    bot.add_cog(PainelCommand(bot))