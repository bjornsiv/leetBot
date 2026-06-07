import discord
from discord.ext import commands
import aiohttp
import os
from dotenv import load_dotenv

from support import getSteamId, create_player_embed, create_match_history_embed


load_dotenv()

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
LEETIFY_API_URL = "https://api-public.cs-prod.leetify.com/v3"

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='?', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')

@bot.command(name='player', help='Fetch stats from Leetify')
async def get_leetify_stats(ctx, user_id: str):
    """Fetch player stats from Leetify API"""   
    async with aiohttp.ClientSession() as session:
        try:
            print(f'Fetching stats for user_id: {user_id}')
            newUserId = getSteamId(user_id)
            print(f'New user ID: {newUserId}')

            url = f"{LEETIFY_API_URL}/profile?steam64_id={newUserId}"
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    embed = create_player_embed(data)
                    
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"Error fetching data. Status: {response.status}")
        except Exception as e:
            await ctx.send(f"Error: {str(e)}")

@bot.command(name='matches', help='Get latest matches from Leetify')
async def get_latest_matches(ctx, user_id: str):
    """Fetch latest matches from Leetify API"""
    async with aiohttp.ClientSession() as session:
        try:
            print(f'Fetching stats for user_id: {user_id}')
            newUserId = getSteamId(user_id)
            print(f'New user ID: {newUserId}')

            url = f"{LEETIFY_API_URL}/profile/matches?steam64_id={newUserId}{user_id}"
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    embed = create_match_history_embed(data)
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"Error fetching match data. Status: {response.status}")
        except Exception as e:
            await ctx.send(f"Error: {str(e)}")
        


if __name__ == '__main__':
    bot.run(DISCORD_TOKEN)
