import os
import random
from datetime import datetime, timedelta, timezone

import discord
from discord.ext import commands

# =========================
# CONFIGURATION
# Add these as environment variables in FadeHost:
# DISCORD_TOKEN (required)
# WELCOME_CHANNEL_ID (optional)
# STAFF_ROLE_ID (optional)
# =========================

TOKEN = os.getenv("DISCORD_TOKEN")
WELCOME_CHANNEL_ID = int(os.getenv("WELCOME_CHANNEL_ID", "0"))
STAFF_ROLE_ID = int(os.getenv("STAFF_ROLE_ID", "0"))

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True

bot = commands.Bot(
    command_prefix="-",
    intents=intents,
    help_command=None
)

# These balances are temporary and reset when the bot restarts.
balances = {}
daily_claims = {}


# =========================
# STARTUP
# =========================

@bot.event
async def setup_hook():
    await bot.tree.sync()


@bot.event
async def on_ready():
    print(f"Elaria is online! {bot.user}")


# =========================
# HELP
# =========================

@bot.hybrid_command(name="help", description="Show Elaria commands")
async def help_command(ctx):
    embed = discord.Embed(
        title="Elaria Commands ð·",
        description="Available commands. Use / or - before the command.",
        color=discord.Color.pink()
    )
    embed.add_field(name="General", value="`/ping` `/-` `-hello` `-help`", inline=False)
    embed.add_field(name="Moderation", value="`/clear` `/kick` `/ban` `/timeout`", inline=False)
    embed.add_field(name="Roles", value="`/addrole` `/removerole`", inline=False)
    embed.add_field(name="Tickets", value="`/ticket` `/ticketclose`", inline=False)
    embed.add_field(name="Games", value="`/roll` `/coinflip`", inline=False)
    embed.add_field(name="Economy", value="`/balance` `/daily`", inline=False)
    await ctx.send(embed=embed)


# =========================
# GENERAL
# =========================

@bot.hybrid_command(name="ping", description="Check whether Elaria is online")
async def ping(ctx):
    await ctx.send(f"Pong! Elaria is online ð ({round(bot.latency * 1000)} ms)")


@bot.hybrid_command(name="hello", description="Welcome to Elaria")
async def hello(ctx):
    await ctx.send("Welcome to Elaria! ð·")


# =========================
# MODERATION
# =========================

@bot.hybrid_command(name="clear", description="Delete 1 to 100 messages")
@commands.has_permissions(manage_messages=True)
async def clear(ctx, amount: int):
    if amount < 1 or amount > 100:
        await ctx.send("Choose a number from 1 to 100.")
        return

    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"Deleted {max(0, len(deleted) - 1)} messages. ð§¹", delete_after=5)


@bot.hybrid_command(name="kick", description="Kick a member")
@commands.has_permissions(kick_members=True)
async def kick(ctx, member: discord.Member, *, reason: str = "No reason provided"):
    if member == ctx.author:
        await ctx.send("You cannot kick yourself.")
        return
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        await ctx.send("You cannot kick a member with an equal or higher role.")
        return
    await member.kick(reason=reason)
    await ctx.send(f"{member.mention} was kicked. Reason: {reason}")


@bot.hybrid_command(name="ban", description="Ban a member")
@commands.has_permissions(ban_members=True)
async def ban(ctx, member: discord.Member, *, reason: str = "No reason provided"):
    if member == ctx.author:
        await ctx.send("You cannot ban yourself.")
        return
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        await ctx.send("You cannot ban a member with an equal or higher role.")
        return
    await member.ban(reason=reason)
    await ctx.send(f"{member.mention} was banned. Reason: {reason}")


@bot.hybrid_command(name="timeout", description="Timeout a member for a number of minutes")
@commands.has_permissions(moderate_members=True)
async def timeout(ctx, member: discord.Member, minutes: int):
    if minutes < 1 or minutes > 40320:
        await ctx.send("Choose between 1 and 40320 minutes.")
        return
    if member == ctx.author:
        await ctx.send("You cannot timeout yourself.")
        return
    if member.top_role >= ctx.author.top_role and ctx.author != ctx.guild.owner:
        await ctx.send("You cannot timeout a member with an equal or higher role.")
        return

    await member.timeout(
        timedelta(minutes=minutes),
        reason=f"Timeout by {ctx.author}"
    )
    await ctx.send(f"{member.mention} was timed out for {minutes} minutes.")


# =========================
# ROLES
# =========================

@bot.hybrid_command(name="addrole", description="Give a role to a member")
@commands.has_permissions(manage_roles=True)
async def addrole(ctx, member: discord.Member, role: discord.Role):
    if role >= ctx.guild.me.top_role:
        await ctx.send("I cannot manage this role. Move my bot role above it.")
        return
    await member.add_roles(role, reason=f"Role added by {ctx.author}")
    await ctx.send(f"Added {role.mention} to {member.mention}.")


@bot.hybrid_command(name="removerole", description="Remove a role from a member")
@commands.has_permissions(manage_roles=True)
async def removerole(ctx, member: discord.Member, role: discord.Role):
    if role >= ctx.guild.me.top_role:
        await ctx.send("I cannot manage this role. Move my bot role above it.")
        return
    await member.remove_roles(role, reason=f"Role removed by {ctx.author}")
    await ctx.send(f"Removed {role.mention} from {member.mention}.")


# =========================
# TICKETS
# =========================

@bot.hybrid_command(name="ticket", description="Open a private support ticket")
async def ticket(ctx):
    guild = ctx.guild
    if guild is None:
        await ctx.send("Use this command inside a server.")
        return

    channel_name = f"ticket-{ctx.author.id}"
    existing = discord.utils.get(guild.text_channels, name=channel_name)
    if existing:
        await ctx.send(f"You already have an open ticket: {existing.mention}")
        return

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(view_channel=False),
        ctx.author: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True
        ),
        guild.me: discord.PermissionOverwrite(
            view_channel=True,
            send_messages=True,
            read_message_history=True
        )
    }

    if STAFF_ROLE_ID:
        staff_role = guild.get_role(STAFF_ROLE_ID)
        if staff_role:
            overwrites[staff_role] = discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            )

    channel = await guild.create_text_channel(
        name=channel_name,
        overwrites=overwrites,
        topic=f"Ticket owner ID: {ctx.author.id}"
    )
    await channel.send(
        f"Welcome {ctx.author.mention}! ð·\n"
        "Please describe your issue. Staff will help you.\n"
        "Use `/ticketclose` or `-ticketclose` when finished."
    )
    await ctx.send(f"Your ticket is open: {channel.mention}")


@bot.hybrid_command(name="ticketclose", description="Close the current support ticket")
async def ticketclose(ctx):
    channel = ctx.channel
    guild = ctx.guild

    if guild is None or not isinstance(channel, discord.TextChannel):
        await ctx.send("Use this command inside a ticket channel.")
        return

    owner_id = None
    if channel.topic and "Ticket owner ID: " in channel.topic:
        try:
            owner_id = int(channel.topic.split("Ticket owner ID: ", 1)[1])
        except ValueError:
            owner_id = None

    is_staff = ctx.author.guild_permissions.manage_channels
    if ctx.author.id != owner_id and not is_staff:
        await ctx.send("Only the ticket owner or staff can close this ticket.")
        return

    if owner_id:
        owner = guild.get_member(owner_id)
        if owner:
            await channel.set_permissions(owner, view_channel=False)

    await channel.edit(name=f"closed-{channel.id}")
    await ctx.send("Ticket closed. ð")


# =========================
# GAMES
# =========================

@bot.hybrid_command(name="roll", description="Roll a six-sided dice")
async def roll(ctx):
    await ctx.send(f"ð² You rolled **{random.randint(1, 6)}**!")


@bot.hybrid_command(name="coinflip", description="Flip a coin")
async def coinflip(ctx):
    await ctx.send(f"ðª **{random.choice(['Heads', 'Tails'])}**!")


# =========================
# ECONOMY
# =========================

@bot.hybrid_command(name="balance", description="Check your coin balance")
async def balance(ctx):
    money = balances.get(ctx.author.id, 0)
    await ctx.send(f"ð° {ctx.author.mention}, your balance is **{money} coins**.")


@bot.hybrid_command(name="daily", description="Collect daily coins")
async def daily(ctx):
    user_id = ctx.author.id
    now = datetime.now(timezone.utc)
    last_claim = daily_claims.get(user_id)

    if last_claim and now - last_claim < timedelta(hours=24):
        remaining = timedelta(hours=24) - (now - last_claim)
        hours = int(remaining.total_seconds() // 3600)
        minutes = int((remaining.total_seconds() % 3600) // 60)
        await ctx.send(f"Come back in **{hours}h {minutes}m**. ð")
        return

    reward = 100
    balances[user_id] = balances.get(user_id, 0) + reward
    daily_claims[user_id] = now
    await ctx.send(f"You received **{reward} coins**! ð·")


# =========================
# WELCOME
# =========================

@bot.event
async def on_member_join(member):
    if not WELCOME_CHANNEL_ID:
        return

    channel = member.guild.get_channel(WELCOME_CHANNEL_ID)
    if channel:
        await channel.send(f"Welcome to Elaria! ð· {member.mention}")


# =========================
# AUTO REPLY + PREFIX COMMANDS
# =========================

@bot.event
async def on_message(message):
    if message.author.bot:
        return

    if message.content.lower().strip() == "elaria?":
        await message.channel.send("Yes? I'm here! ð·")

    await bot.process_commands(message)


# =========================
# ERROR HANDLING
# =========================

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You don't have permission to use this command.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("A required argument is missing.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Invalid member, role, or number.")
    elif isinstance(error, commands.CommandNotFound):
        return
    elif isinstance(error, commands.CommandInvokeError):
        print(f"Command error: {error.original}")
        await ctx.send("Something went wrong. Check the bot permissions and logs.")
    else:
        print(f"Command error: {error}")


# =========================
# RUN
# =========================

if not TOKEN:
    raise RuntimeError("DISCORD_TOKEN is missing from environment variables.")

bot.run(TOKEN)