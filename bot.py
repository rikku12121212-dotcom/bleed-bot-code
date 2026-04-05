import discord
from discord.ext import commands
from flask import Flask
from threading import Thread
import os

# ───────── KEEP ALIVE (24/7) ─────────
app = Flask('')

@app.route('/')
def home():
    return "Bot activo 🟢"

def run():
    app.run(host='0.0.0.0', port=10000)

def keep_alive():
    t = Thread(target=run)
    t.start()

# ───────── BOT CONFIG ─────────
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

JOIN_CHANNEL_ID = 1490133177371725865  # 🔥 PONÉ TU ID ACA

voice_owners = {}

# ───────── READY ─────────
@bot.event
async def on_ready():
    print(f"🟢 Bot listo como {bot.user}")

# ───────── CREAR VC ─────────
@bot.event
async def on_voice_state_update(member, before, after):
    if after.channel and after.channel.id == JOIN_CHANNEL_ID:
        guild = member.guild

        vc = await guild.create_voice_channel(
            name=f"{member.name}'s room"
        )

        await member.move_to(vc)
        voice_owners[vc.id] = member.id

        await vc.set_permissions(member, manage_channels=True, connect=True)

        view = VCControlPanel(vc.id)
        try:
            await vc.send("🩸 Panel de control", view=view)
        except:
            pass

    # 🗑️ BORRAR SI QUEDA VACÍO
    if before.channel and before.channel.id in voice_owners:
        if len(before.channel.members) == 0:
            voice_owners.pop(before.channel.id)
            await before.channel.delete()

# ───────── PANEL BOTONES ─────────
class VCControlPanel(discord.ui.View):
    def __init__(self, vc_id):
        super().__init__(timeout=None)
        self.vc_id = vc_id

    def is_owner(self, interaction):
        return voice_owners.get(self.vc_id) == interaction.user.id

    @discord.ui.button(label="🔒 Lock", style=discord.ButtonStyle.red)
    async def lock(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_owner(interaction):
            return await interaction.response.send_message("No sos el dueño", ephemeral=True)

        vc = interaction.guild.get_channel(self.vc_id)
        await vc.set_permissions(interaction.guild.default_role, connect=False)
        await interaction.response.send_message("🔒 VC bloqueado", ephemeral=True)

    @discord.ui.button(label="🔓 Unlock", style=discord.ButtonStyle.green)
    async def unlock(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_owner(interaction):
            return await interaction.response.send_message("No sos el dueño", ephemeral=True)

        vc = interaction.guild.get_channel(self.vc_id)
        await vc.set_permissions(interaction.guild.default_role, connect=True)
        await interaction.response.send_message("🔓 VC desbloqueado", ephemeral=True)

    @discord.ui.button(label="👁️ Hide", style=discord.ButtonStyle.gray)
    async def hide(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_owner(interaction):
            return await interaction.response.send_message("No sos el dueño", ephemeral=True)

        vc = interaction.guild.get_channel(self.vc_id)
        await vc.set_permissions(interaction.guild.default_role, view_channel=False)
        await interaction.response.send_message("🙈 VC oculto", ephemeral=True)

    @discord.ui.button(label="👁️ Unhide", style=discord.ButtonStyle.blurple)
    async def unhide(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_owner(interaction):
            return await interaction.response.send_message("No sos el dueño", ephemeral=True)

        vc = interaction.guild.get_channel(self.vc_id)
        await vc.set_permissions(interaction.guild.default_role, view_channel=True)
        await interaction.response.send_message("👁️ VC visible", ephemeral=True)

    @discord.ui.button(label="✏️ Rename", style=discord.ButtonStyle.secondary)
    async def rename(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_owner(interaction):
            return await interaction.response.send_message("No sos el dueño", ephemeral=True)

        await interaction.response.send_message("Escribí el nuevo nombre:", ephemeral=True)

        def check(m):
            return m.author == interaction.user

        msg = await bot.wait_for("message", check=check)
        vc = interaction.guild.get_channel(self.vc_id)

        await vc.edit(name=msg.content)
        await msg.delete()

    @discord.ui.button(label="👑 Transfer", style=discord.ButtonStyle.primary)
    async def transfer(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not self.is_owner(interaction):
            return await interaction.response.send_message("No sos el dueño", ephemeral=True)

        await interaction.response.send_message("Mencioná al nuevo dueño:", ephemeral=True)

        def check(m):
            return m.author == interaction.user

        msg = await bot.wait_for("message", check=check)

        if msg.mentions:
            new_owner = msg.mentions[0]
            voice_owners[self.vc_id] = new_owner.id
            await interaction.followup.send(f"👑 Nuevo dueño: {new_owner}", ephemeral=True)

        await msg.delete()

# ───────── RUN ─────────
keep_alive()
bot.run(os.getenv("TOKEN"))