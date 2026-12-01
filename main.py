
import os
import discord
from discord.ext import commands

TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
intents.members = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Elaria is online! {bot.user}")

@bot.tree.command(name="ping", description="Check Elaria")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message("Elaria is online! 💗")

@bot.tree.command(name="hello", description="Welcome to Elaria")
async def hello(interaction: discord.Interaction):
    await interaction.response.send_message("Welcome to Elaria! 🌷")

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing")

bot.run(TOKEN)
