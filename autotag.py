
import discord
from discord.ext import commands
import json
import os
import re

DATA_FILE = "database/autotags.json"


class AutoTag(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        os.makedirs("database", exist_ok=True)

        if not os.path.exists(DATA_FILE):
            with open(DATA_FILE, "w") as f:
                json.dump({}, f)

    def load_data(self):
        with open(DATA_FILE, "r") as f:
            return json.load(f)

    def save_data(self, data):
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)

    @commands.hybrid_command(name="autotag", description="Manage automatic role mentions")
    @commands.has_permissions(manage_guild=True)
    async def autotag(self, ctx, action: str, keyword: str = None, role: discord.Role = None):
        data = self.load_data()
        guild_id = str(ctx.guild.id)

        if action.lower() == "add":
            if not keyword or not role:
                return await ctx.send("Usage: `-autotag add elaria @Role`")

            data.setdefault(guild_id, {})
            data[guild_id][keyword.lower()] = role.id
            self.save_data(data)

            return await ctx.send(
                f"✅ AutoTag added: **{keyword}** → {role.mention}"
            )

        if action.lower() == "remove":
            if not keyword or keyword.lower() not in data.get(guild_id, {}):
                return await ctx.send("❌ AutoTag not found.")

            del data[guild_id][keyword.lower()]
            self.save_data(data)
            return await ctx.send(f"✅ Removed **{keyword}**.")

        if action.lower() == "list":
            tags = data.get(guild_id, {})
            if not tags:
                return await ctx.send("No AutoTags configured.")

            lines = []
            for word, role_id in tags.items():
                role = ctx.guild.get_role(role_id)
                lines.append(f"**{word}** → {role.mention if role else 'Role unavailable'}")

            return await ctx.send("\n".join(lines))

        await ctx.send("Actions: `add`, `remove`, `list`")

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return

        data = self.load_data()
        tags = data.get(str(message.guild.id), {})

        words = re.findall(r"\b[\w-]+\b", message.content.lower())

        for word in words:
            if word in tags:
                role = message.guild.get_role(tags[word])
                if role:
                    await message.channel.send(
                        f"{message.author.mention} {role.mention}"
                    )
                    break


async def setup(bot):
    await bot.add_cog(AutoTag(bot))
