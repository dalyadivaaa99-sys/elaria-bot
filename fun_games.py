
import random
import discord
from discord.ext import commands
from .game_utils import make_embed


class FunGames(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name="rps", description="Rock Paper Scissors")
    async def rps(self, ctx, choice: str):
        choices = ["rock", "paper", "scissors"]
        choice = choice.lower()

        if choice not in choices:
            return await ctx.send("Choose: rock, paper, or scissors.")

        bot_choice = random.choice(choices)

        if choice == bot_choice:
            result = "It's a draw! 🤝"
        elif (
            (choice == "rock" and bot_choice == "scissors")
            or (choice == "paper" and bot_choice == "rock")
            or (choice == "scissors" and bot_choice == "paper")
        ):
            result = "You win! 🎉"
        else:
            result = "I win! 🤖"

        await ctx.send(embed=make_embed(
            "Rock Paper Scissors ✊",
            f"You: **{choice}**\n"
            f"Elaria: **{bot_choice}**\n\n{result}"
        ))

    @commands.hybrid_command(name="guessword", description="Guess the hidden word")
    async def guessword(self, ctx, *, answer: str):
        words = ["flower", "discord", "elaria", "moon", "diamond"]
        secret = random.choice(words)

        if answer.lower() == secret:
            result = "Correct! You won! 🎉"
        else:
            result = f"Not correct! The word was **{secret}**."

        await ctx.send(embed=make_embed(
            "Guess The Word 🔤",
            result
        ))

    @commands.hybrid_command(name="chairs", description="Musical chairs game")
    async def chairs(self, ctx):
        players = [
            member for member in ctx.guild.members
            if not member.bot
        ]

        if len(players) < 2:
            return await ctx.send("At least 2 members are needed.")

        winner = random.choice(players)

        await ctx.send(embed=make_embed(
            "Musical Chairs 🪑",
            f"🏆 Winner: {winner.mention}"
        ))

    @commands.hybrid_command(name="deathwheel", description="Random wheel")
    async def deathwheel(self, ctx):
        results = [
            "Lucky! 🍀",
            "Try again! 🎯",
            "You are safe! ✨",
            "The wheel chose you! 🎡"
        ]

        await ctx.send(embed=make_embed(
            "Mystery Wheel 🎡",
            random.choice(results)
        ))


async def setup(bot):
    await bot.add_cog(FunGames(bot))
