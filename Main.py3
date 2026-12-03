import time
import discord
from discord.ext import commands


class MemberTagSelect(discord.ui.Select):
    def __init__(self, members: list[discord.Member], requester_id: int):
        self.requester_id = requester_id
        options = [
            discord.SelectOption(
                label=member.display_name[:100],
                value=str(member.id),
                description=f"Username: {member.name}"[:100]
            )
            for member in members[:25]
        ]
        super().__init__(
            placeholder="Choose the member to mention...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.requester_id:
            return await interaction.response.send_message(
                "Only the person who typed the name can choose.",
                ephemeral=True
            )
        member = interaction.guild.get_member(int(self.values[0]))
        if member is None:
            return await interaction.response.edit_message(
                content="That member is no longer available.", view=None
            )
        await interaction.response.edit_message(content=member.mention, view=None)


class MemberTagView(discord.ui.View):
    def __init__(self, members: list[discord.Member], requester_id: int):
        super().__init__(timeout=60)
        self.add_item(MemberTagSelect(members, requester_id))

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True


class AutomaticMemberTag(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot
        self.last_tag_time = {}

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot or message.guild is None:
            return

        query = message.content.strip().casefold()
        if not query:
            return

        # Five-second cooldown per person to reduce accidental repeated pings.
        key = (message.guild.id, message.author.id)
        now = time.monotonic()
        if now - self.last_tag_time.get(key, 0) < 5:
            return

        exact_matches = [
            member for member in message.guild.members
            if not member.bot and query in {
                member.display_name.casefold(),
                member.name.casefold(),
                (member.global_name or "").casefold()
            }
        ]
        if not exact_matches:
            return

        self.last_tag_time[key] = now

        if len(exact_matches) == 1:
            await message.reply(
                exact_matches[0].mention,
                mention_author=False,
                allowed_mentions=discord.AllowedMentions(
                    users=True, roles=False, everyone=False
                )
            )
            return

        await message.reply(
            f"I found {len(exact_matches)} members with that exact name. Choose the right one:",
            view=MemberTagView(exact_matches[:25], message.author.id),
            mention_author=False
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(AutomaticMemberTag(bot))
