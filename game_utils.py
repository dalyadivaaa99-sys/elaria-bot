
import random
import discord

def make_embed(title, description, color=discord.Color.blurple()):
    embed = discord.Embed(
        title=f"🎮 {title}",
        description=description,
        color=color
    )
    embed.set_footer(text="Elaria Games ✦")
    return embed

def roll_dice():
    return random.randint(1, 6)

def coin_flip():
    return random.choice(["Heads 🪙", "Tails 🪙"])

def random_number(minimum=1, maximum=100):
    return random.randint(minimum, maximum)

def choose_random(items):
    return random.choice(items)

def shuffle_items(items):
    result = list(items)
    random.shuffle(result)
    return result
