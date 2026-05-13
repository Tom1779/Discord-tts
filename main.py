import discord
import asyncio
import edge_tts
import os
from dotenv import load_dotenv

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True

bot = discord.Client(intents=intents)

TARGET_USER_ID = int(os.environ["TARGET_USER_ID"])
VOICE_CHANNEL_ID = int(os.environ["VOICE_CHANNEL_ID"])
VOICE = "en-HK-SamNeural"  # change this to whichever you want

voice_client = None

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.event
async def on_message(message):
    global voice_client

    # Join command
    if message.content == "!join":
        channel = bot.get_channel(VOICE_CHANNEL_ID)
        if voice_client is None or not voice_client.is_connected():
            voice_client = await channel.connect()
            await message.channel.send("Joined voice channel!")
        else:
            await message.channel.send("Already in voice channel!")
        return

    # Leave command
    if message.content == "!leave":
        if voice_client and voice_client.is_connected():
            await voice_client.disconnect()
            voice_client = None
            await message.channel.send("Left voice channel!")
        return

    # TTS logic
    if message.author.id != TARGET_USER_ID:
        return
    if not message.content:
        return
    if voice_client is None or not voice_client.is_connected():
        return

    while voice_client.is_playing():
        await asyncio.sleep(0.5)

    communicate = edge_tts.Communicate(message.content, VOICE)
    await communicate.save("tts_output.mp3")

    voice_client.play(
        discord.FFmpegPCMAudio("tts_output.mp3"),
        after=lambda e: print(f"Error: {e}" if e else "")
    )

bot.run(os.environ["DISCORD_TOKEN"])