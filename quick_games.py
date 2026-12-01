
import random
import discord
from discord.ext import commands
from .game_utils import make_embed


class QuickGames(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="fastclick", description="Quick reaction game")
    async def fastclick(self, ctx):
        number = random.randint(1, 9)
        await ctx.send(embed=make_embed(
            "Fast Click ⚡",
            f"Click the number: **{number}**"
        ))

    @commands.hybrid_command(name="fasttype", description="Typing challenge")
    async def fasttype(self, ctx):
        words = ["ELARIA", "DISCORD", "GAMING", "VICTORY"]
        word = random.choice(words)
        await ctx.send(embed=make_embed(
            "Fast Type ⌨️",
            f"Type this word:\n\n**{word}**"
        ))

    @commands.hybrid_command(name="textreverse", description="Reverse your text")
    async def textreverse(self, ctx, *, text: str):
        await ctx.send(embed=make_embed(
            "Text Reverse",
            f"Original: {text}\nReversed: {text[::-1]}"
        ))

    @commands.hybrid_command(name="findletter", description="Find a letter in text")
    async def findletter(self, ctx, letter: str, *, text: str):
        if len(letter) != 1:
            return await ctx.send("Please enter only one letter.")

        count = text.lower().count(letter.lower())
        await ctx.send(embed=make_embed(
            "Find Letter 🔎",
            f"Letter: **{letter}**\nFound: **{count}** times"
        ))

    @commands.hybrid_command(name="sortnumbers", description="Sort numbers")
    async def sortnumbers(self, ctx, *, numbers: str):
        try:
            values = [int(x) for x in numbers.split()]
        except ValueError:
            return await ctx.send("Enter numbers separated by spaces.")

        values.sort()
        await ctx.send(embed=make_embed(
            "Sort Numbers 🔢",
            " → ".join(map(str, values))
        ))

    @commands.hybrid_command(name="guesscolor", description="Guess a color")
    async def guesscolor(self, ctx, color: str):
        colors = ["red", "blue", "green", "yellow", "purple"]
        answer = random.choice(colors)

        result = "Correct! 🎉" if color.lower() == answer else f"Not quite! The color was **{answer}**."

        await ctx.send(embed=make_embed("Guess Color 🎨", result))

    @commands.hybrid_command(name="emoji", description="Get a random emoji")
    async def emoji(self, ctx):
        emojis = ["🌷", "✨", "🎮", "💎", "🦋", "🌙", "⭐"]
        await ctx.send(embed=make_embed(
            "Random Emoji",
            random.choice(emojis)
        ))


async def setup(bot):
    await bot.add_cog(QuickGames(bot))
