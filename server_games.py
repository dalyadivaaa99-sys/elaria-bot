
import discord
from discord.ext import commands
from .game_utils import make_embed, roll_dice, coin_flip, random_number


class ServerGames(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="dice", description="Roll a dice")
    async def dice(self, ctx):
        number = roll_dice()
        embed = make_embed(
            "Dice Roll",
            f"{ctx.author.mention} rolled **{number}** 🎲"
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="coinflip", description="Flip a coin")
    async def coinflip(self, ctx):
        result = coin_flip()
        embed = make_embed(
            "Coin Flip",
            f"{ctx.author.mention} got **{result}**"
        )
        await ctx.send(embed=embed)

    @commands.hybrid_command(name="roulette", description="Random number game")
    async def roulette(self, ctx):
        number = random_number(1, 6)
        embed = make_embed(
            "Roulette",
            f"🎯 Your number is **{number}**"
        )
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(ServerGames(bot))
