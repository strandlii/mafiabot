import discord
from discord.ext import commands, tasks
from datetime import datetime, timedelta
import json
import os

TOKEN = os.getenv("TOKEN")
DATA_FILE = "timers.json"

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

def load_timers():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_timers(timers):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(timers, f, indent=2)

def add_timer(user_id: int, username: str, action: str, location: str, hours: int):
    timers = load_timers()
    end_time = datetime.now() + timedelta(hours=hours)

    timer = {
        "id": (max([t["id"] for t in timers], default=0) + 1),
        "user_id": user_id,
        "username": username,
        "action": action,
        "location": location,
        "end_time": end_time.isoformat()
    }

    timers.append(timer)
    save_timers(timers)
    return timer

@bot.event
async def on_ready():
    print(f"Logget inn som {bot.user}")
    check_timers.start()

@bot.command()
async def bedrift(ctx, location: str, hours: int):
    timer = add_timer(ctx.author.id, ctx.author.name, "Bedrift", location, hours)
    end_time = datetime.fromisoformat(timer["end_time"])
    await ctx.send(f"🏢 Bedrift i {location} startet! Ferdig kl {end_time.strftime('%H:%M')} (ID {timer['id']})")

@bot.command()
async def skip(ctx, location: str, hours: int):
    timer = add_timer(ctx.author.id, ctx.author.name, "Skip", location, hours)
    end_time = datetime.fromisoformat(timer["end_time"])
    await ctx.send(f"🚢 Skip sendt til {location}! Ferdig kl {end_time.strftime('%H:%M')} (ID {timer['id']})")

@bot.command()
async def status(ctx):
    timers = load_timers()
    if not timers:
        await ctx.send("Ingen aktive timers.")
        return

    lines = []
    for t in timers:
        end_time = datetime.fromisoformat(t["end_time"])
        lines.append(f"{t['id']} | {t['username']} | {t['action']} {t['location']} | Ferdig {end_time.strftime('%H:%M')}")

    await ctx.send("\n".join(lines))

@bot.command()
async def cancel(ctx, timer_id: int):
    timers = load_timers()
    new_list = [t for t in timers if t["id"] != timer_id]
    save_timers(new_list)
    await ctx.send(f"Timer {timer_id} slettet.")

@tasks.loop(seconds=30)
async def check_timers():
    timers = load_timers()
    now = datetime.now()
    updated = []

    for t in timers:
        end_time = datetime.fromisoformat(t["end_time"])
        if now >= end_time:
            user = await bot.fetch_user(t["user_id"])
            await user.send(f"{t['action']} i {t['location']} er ferdig!")
        else:
            updated.append(t)

    save_timers(updated)

bot.run(TOKEN)
