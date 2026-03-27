import os

# Single instance lock — must run BEFORE anything else
from single_instance import ensure_single_instance
ensure_single_instance()

os.system("pip install -r requirements.txt")
import asyncio
import traceback
from threading import Thread
from datetime import datetime

import aiohttp
import discord
from discord.ext import commands

# region agent log
import json
import time
import uuid

_DBG_LOG_PATH = os.path.join(os.path.dirname(__file__), "debug-a38472.log")
_DBG_SESSION_ID = "a38472"

def _dbg(run_id: str, hypothesis_id: str, location: str, message: str, data: dict | None = None) -> None:
    try:
        payload = {
            "sessionId": _DBG_SESSION_ID,
            "runId": run_id,
            "hypothesisId": hypothesis_id,
            "location": location,
            "message": message,
            "data": data or {},
            "timestamp": int(time.time() * 1000),
            "id": f"log_{int(time.time()*1000)}_{uuid.uuid4().hex[:8]}",
        }
        with open(_DBG_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")
    except Exception:
        pass

# endregion


from core import Context
from core.Cog import Cog
from core.Cybork import Cybork
from utils.Tools import *
from utils.config import *

import jishaku
import cogs 



#Configuring Jishaku behavior
os.environ["JISHAKU_NO_DM_TRACEBACK"] = "False"
os.environ["JISHAKU_HIDE"] = "True"
os.environ["JISHAKU_NO_UNDERSCORE"] = "True"
os.environ["JISHAKU_FORCE_PAGINATOR"] = "True"


client = Cybork()
tree = client.tree
TOKEN = os.getenv("TOKEN")

# region global command dedupe (root-level)
# This prevents duplicate responses if the same command gets dispatched twice.
import asyncio as _asyncio
_dedupe_lock = _asyncio.Lock()
_dedupe_seen: dict[str, int] = {}
_dedupe_ttl_ms = 10_000  # 10s window for duplicates

@client.check
async def _dedupe_check(ctx: commands.Context) -> bool:
    try:
        interaction_id = getattr(getattr(ctx, "interaction", None), "id", None)
        message_id = getattr(getattr(ctx, "message", None), "id", None)
        key = interaction_id or message_id
        if key is None:
            return True

        now_ms = int(time.time() * 1000)
        k = str(int(key))

        async with _dedupe_lock:
            # prune old keys
            cutoff = now_ms - _dedupe_ttl_ms
            for old_k in [x for x, ts in _dedupe_seen.items() if ts < cutoff]:
                _dedupe_seen.pop(old_k, None)

            if k in _dedupe_seen:
                _dbg(
                    "pre",
                    "H3",
                    "main.py:_dedupe_check",
                    "Blocked duplicate command dispatch",
                    {
                        "command": getattr(getattr(ctx, "command", None), "qualified_name", None),
                        "interactionId": int(interaction_id) if interaction_id is not None else None,
                        "messageId": int(message_id) if message_id is not None else None,
                        "authorId": int(getattr(getattr(ctx, "author", None), "id", 0) or 0),
                    },
                )
                return False

            _dedupe_seen[k] = now_ms
            return True
    except Exception:
        return True
# endregion




@client.event
async def on_ready():
    await client.wait_until_ready()
    
    print("""
           \033[1;35m

        ____   ___  _   _ _   _ 
       / ___| / _ \\| \\ | | | | |
       \\___ \\| | | |  \\| | | | |
        ___) | |_| | |\\  | |_| |
       |____/ \\___/|_| \\_| \\___/ 

       \033[0m
           """)
    print("Loaded & Online!")
    print(f"Logged in as: {client.user}")
    print(f"Connected to: {len(client.guilds)} guilds")
    print(f"Connected to: {len(client.users)} users")
    try:
        synced = await client.tree.sync()
        all_commands = list(client.commands)
        print(f"Synced Total {len(all_commands)} Client Commands and {len(synced)} Slash Commands")
    except Exception as e:
        print(e)


@client.event
async def on_command_completion(context: commands.Context) -> None:
    # Hypothesis H1: completion handler is firing multiple times for same command/message.
    try:
        interaction_id = getattr(getattr(context, "interaction", None), "id", None)
        message_id = getattr(getattr(context, "message", None), "id", None)
        _dbg(
            "pre",
            "H1",
            "main.py:on_command_completion",
            "on_command_completion fired",
            {
                "shardId": getattr(context.bot, "shard_id", None),
                "command": getattr(context.command, "qualified_name", None),
                "interactionId": int(interaction_id) if interaction_id is not None else None,
                "messageId": int(message_id) if message_id is not None else None,
                "authorId": int(getattr(getattr(context, "author", None), "id", 0) or 0),
            },
        )
    except Exception:
        pass

    if context.author.id in OWNER_IDS:
        return

    full_command_name = context.command.qualified_name
    split = full_command_name.split("\n")
    executed_command = str(split[0])
    webhook_url = "https://discord.com/api/webhooks/1252219587043528715/5x6f-jZoBajQ3mUVDnP2_ecd5yalg8ff_Stc2L9zxSuuVc51Hyihp4MKyIgXtThY91j7"
    async with aiohttp.ClientSession() as session:
        webhook = discord.Webhook.from_url(webhook_url, session=session)

        if context.guild is not None:
            try:
                embed = discord.Embed(color=0x000000)
                avatar_url = context.author.avatar.url if context.author.avatar else context.author.default_avatar.url
                embed.set_author(
                    name=f"Executed {executed_command} Command By : {context.author}",
                    icon_url=avatar_url
                )
                embed.set_thumbnail(url=avatar_url)
                embed.add_field(name="<:right:1244660443323306118> Command Name :",
                                value=f"{executed_command}",
                                inline=False)
                embed.add_field(
                    name="<:right:1244660443323306118> Command Executed By :",
                    value=f"{context.author} | ID: [{context.author.id}](https://discord.com/users/{context.author.id})",
                    inline=False)
                embed.add_field(
                    name="<:right:1244660443323306118> Command Executed In :",
                    value=f"{context.guild.name} | ID: [{context.guild.id}](https://discord.com/guilds/{context.guild.id})",
                    inline=False)
                embed.add_field(
                    name="<:right:1244660443323306118> Command Executed In Channel :",
                    value=f"{context.channel.name} | ID: [{context.channel.id}](https://discord.com/channels/{context.guild.id}/{context.channel.id})",
                    inline=False)

                embed.timestamp = discord.utils.utcnow()
                embed.set_footer(text=f"{STUDIO_NAME}™ ❤️",
                                 icon_url=client.user.display_avatar.url)

                
                await webhook.send(embed=embed)
            except Exception as e:
                print(f'Command failed: {e}')
                traceback.print_exc()
        else:
            try:
                embed1 = discord.Embed(color=0x000000)
                avatar_url = context.author.avatar.url if context.author.avatar else context.author.default_avatar.url
                embed1.set_author(
                    name=f"Executed {executed_command} Command By : {context.author}",
                    icon_url=avatar_url
                )
                embed1.set_thumbnail(url=avatar_url)
                embed1.add_field(name="<:right:1244660443323306118> Command Name :",
                                 value=f"{executed_command}",
                                 inline=False)
                embed1.add_field(
                    name="<:right:1244660443323306118> Command Executed By :",
                    value=f"{context.author} | ID: [{context.author.id}](https://discord.com/users/{context.author.id})",
                    inline=False)
                embed1.set_footer(text=f"Powered by {STUDIO_NAME}™",
                                  icon_url=client.user.display_avatar.url)
                print("Sending embed1 to webhook...")
                await webhook.send(embed=embed1)
                print("Embed1 sent successfully.")
            except Exception as e:
                print(f'Command failed: {e}')
                traceback.print_exc()


from flask import Flask
from threading import Thread

app = Flask(__name__)


@app.route('/')
def home():
    return f"© {STUDIO_NAME} 2024"


def run():
    app.run(host='0.0.0.0', port=8080)


def keep_alive():
    server = Thread(target=run)
    server.start()


keep_alive()


async def main():
    async with client:
        os.system("cls" if os.name == "nt" else "clear")
        #await client.load_extension("cogs")
        await client.load_extension("jishaku")
        await client.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
