import discord
from discord.ext import commands


class MemberTagSelect(discord.ui.Select):
    def __init__(self, members: list[discord.Member], requester_id: int):
        self.requester_id = requester_id

        options = []
        for member in members[:25]:
            label = member.display_name[:100]
            detail = f"Username: {member.name}"[:100]
            options.append(
                discord.SelectOption(
                    label=label,
                    value=str(member.id),
                    description=detail
                )
            )

        super().__init__(
            placeholder="Choose the member to mention...",
            min_values=1,
            max_values=1,
            options=options
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.requester_id:
            return await interaction.response.send_message(
                "Only the person who used this command can choose.",
                ephemeral=True
            )

        member_id = int(self.values[0])
        member = interaction.guild.get_member(member_id)

        if member is None:
            return await interaction.response.edit_message(
                content="I can't find that member anymore.",
                view=None
            )

        await interaction.response.edit_message(
            content=f"{member.mention}",
            view=None
        )


class MemberTagView(discord.ui.View):
    def __init__(self, members: list[discord.Member], requester_id: int):
        super().__init__(timeout=60)
        self.add_item(MemberTagSelect(members, requester_id))

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True


class MemberTag(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.hybrid_command(
        name="tag",
        description="Find a server member by name and mention them"
    )
    @commands.cooldown(1, 10, commands.BucketType.user)
    async def tag(self, ctx: commands.Context, *, name: str):
        if ctx.guild is None:
            return await ctx.send("This command can only be used in a server.")

        query = name.strip().casefold()
        if not query:
            return await ctx.send("Please enter a member name. Example: `-tag Devin`")

        # Search the server member list using display name, username, and global name.
        members = list(ctx.guild.members)

        exact = [
            member for member in members
            if query in {
                member.display_name.casefold(),
                member.name.casefold(),
                (member.global_name or "").casefold()
            }
        ]

        if exact:
            matches = exact
        else:
            matches = [
                member for member in members
                if query in member.display_name.casefold()
                or query in member.name.casefold()
                or query in (member.global_name or "").casefold()
            ]

        matches = [member for member in matches if not member.bot]

        if not matches:
            return await ctx.send(f"I couldn't find a member named **{discord.utils.escape_markdown(name)}**.")

        if len(matches) == 1:
            return await ctx.send(matches[0].mention)

        if len(matches) > 25:
            matches = matches[:25]
            note = "\nShowing the first 25 matches."
        else:
            note = ""

        view = MemberTagView(matches, ctx.author.id)
        await ctx.send(
            f"I found **{len(matches)}** matching members. Choose one below:{note}",
            view=view
        )


async def setup(bot: commands.Bot):
    await bot.add_cog(MemberTag(bot))