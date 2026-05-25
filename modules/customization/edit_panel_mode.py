import disnake
from disnake.ext import commands

from functions.emoji import emoji
from functions.database import database as db
from functions.message import message, embed_message

class EditPanelMode:
    @staticmethod
    def panel_mode_change_components(inter: disnake.MessageInteraction) -> list[disnake.ui.Container]:
        panel_mode_config = db.get_document("custom_panel_mode") or {}
        panel_mode = panel_mode_config.get("mode", "buttons")
        
        colors = db.get_document("custom_colors")
        primary_color_hex = colors.get("primary")

        container_kwargs = {}
        if primary_color_hex:
            primary_color = int(primary_color_hex.replace("#", ""), 16)
            container_kwargs["accent_colour"] = disnake.Colour(primary_color)

        return [
            disnake.ui.Container(
                disnake.ui.TextDisplay(f"# {emoji.z0}{emoji.z1}{emoji.z2}{emoji.z3}{emoji.z4}{emoji.z5}{emoji.z6}{emoji.z7}\n-# Painel > **Personalização**"),
                disnake.ui.Separator(),
                disnake.ui.TextDisplay(
                    "Selecione o modo de exibição do painel principal.\n"
                    "Você pode escolher entre **Botões** ou **Select Menu**."
                ),
                disnake.ui.Separator(spacing=disnake.SeparatorSpacing.small),
                disnake.ui.TextDisplay(f"**Modo atual:** {"`Botões`" if panel_mode == "buttons" else "`Select Menu`"}"),
                disnake.ui.ActionRow(
                    disnake.ui.StringSelect(
                        placeholder="Selecione o modo de exibição do painel",
                        custom_id="Personalizacao_EditarModoExibicaoPainel",
                        options=[
                            disnake.SelectOption(
                                label="Botões", 
                                value="buttons", 
                                description="Exibir opções do painel como botões", 
                                default=panel_mode == "buttons", 
                                emoji=emoji.commands
                            ),
                            disnake.SelectOption(
                                label="Select Menu", 
                                value="select", 
                                description="Exibir opções do painel em um menu suspenso", 
                                default=panel_mode == "select", 
                                emoji=emoji.embed
                            ),
                        ]
                    )
                ),
                **container_kwargs,
            ),
            disnake.ui.ActionRow(
                disnake.ui.Button(label="Voltar", style=disnake.ButtonStyle.grey,
                                  emoji=emoji.back, custom_id="Painel_Personalizacao"),
            )
        ]

    @staticmethod
    def panel_mode_change_embed(inter: disnake.MessageInteraction):
        panel_mode_config = db.get_document("custom_panel_mode") or {}
        panel_mode = panel_mode_config.get("mode", "buttons")
        
        colors = db.get_document("custom_colors")
        primary_color_hex = colors.get("primary")

        embed = disnake.Embed(
            title=f"Modo de Exibição do Painel",
            description="Selecione o modo de exibição do painel principal.\nVocê pode escolher entre **Botões** ou **Select Menu**.",
        )
        if primary_color_hex:
            primary_color = int(primary_color_hex.replace("#", ""), 16)
            embed.color = primary_color

        embed.add_field(
            name="Modo atual:",
            value=f"{'`Botões`' if panel_mode == 'buttons' else '`Select Menu`'}"
        )

        components = [
            disnake.ui.ActionRow(
                disnake.ui.StringSelect(
                    placeholder="Selecione o modo de exibição do painel",
                    custom_id="Personalizacao_EditarModoExibicaoPainel",
                    options=[
                        disnake.SelectOption(
                            label="Botões", 
                            value="buttons", 
                            description="Exibir opções do painel como botões", 
                            default=panel_mode == "buttons", 
                            emoji=emoji.commands
                        ),
                        disnake.SelectOption(
                            label="Select Menu", 
                            value="select", 
                            description="Exibir opções do painel em um menu suspenso", 
                            default=panel_mode == "select", 
                            emoji=emoji.embed
                        ),
                    ]
                )
            ),
            disnake.ui.ActionRow(
                disnake.ui.Button(label="Voltar", style=disnake.ButtonStyle.grey,
                                  emoji=emoji.back, custom_id="Painel_Personalizacao"),
            )
        ]
        return embed, components
