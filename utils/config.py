import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.environ.get("TOKEN")
NAME = os.environ.get("BOT_NAME", "Cybork")
STUDIO_NAME = os.environ.get("STUDIO_NAME", "NothingHide Studio")
server = "https://discord.com/invite/odx"
ch = "https://discord.com/channels/699587669059174461/1271825678710476911"

# Load owner IDs from .env, split by comma, and convert to integer
owners_env = os.environ.get("OWNER_IDS")
if owners_env:
    OWNER_IDS = [int(x.strip()) for x in owners_env.split(",") if x.strip().isdigit()]
else:
    OWNER_IDS = [213347081799073793, 1070619070468214824] # Fallback if .env not set

BotName = NAME
serverLink = "https://discord.com/invite/odx"