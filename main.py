import discord
from discord.ext import commands
import aiohttp
import os
from dotenv import load_dotenv
import csv

load_dotenv()

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
LEETIFY_API_URL = "https://api-public.cs-prod.leetify.com/v3"

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')

@bot.command(name='leetify', help='Fetch stats from Leetify')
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
                    
                    embed = discord.Embed(
                        title=f"Leetify Stats - {data.get('nickname', 'Unknown')}",
                        color=discord.Color.blue()
                    )
                    embed.add_field(
                        name="Stats",
                        value=f"Data: {data}",
                        inline=False
                    )
                    
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"Error fetching data. Status: {response.status}")
        except Exception as e:
            await ctx.send(f"Error: {str(e)}")

@bot.command(name='publish', help='Publish a message with Leetify data')
async def publish_message(ctx, channel_id: int, user_id: str):
    """Publish formatted Leetify data to a specific channel"""
    try:
        channel = bot.get_channel(channel_id)
        if not channel:
            await ctx.send("Channel not found!")
            return
        
        async with aiohttp.ClientSession() as session:
            url = f"{LEETIFY_API_URL}/players/{user_id}"
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    
                    embed = discord.Embed(
                        title=f"{data.get('nickname', 'Unknown')} - Leetify Stats",
                        color=discord.Color.green()
                    )
                    embed.add_field(name="Player", value=data.get('nickname', 'N/A'), inline=True)
                    embed.set_footer(text="Data from Leetify API")
                    
                    await channel.send(embed=embed)
                    await ctx.send(f"Message published to {channel.mention}")
                else:
                    await ctx.send(f"Error fetching data. Status: {response.status}")
    except Exception as e:
        await ctx.send(f"Error: {str(e)}")

def getSteamId(arg):
    newArg = arg.lower()
    idMatch = False
    with open('players.csv', newline='') as csvfile:
        csvreader = csv.reader(csvfile)
        for row in csvreader:
            if(row[0].lower() == newArg):
                idMatch = True
                return row[1]
        if not idMatch:
            return newArg

if __name__ == '__main__':
    bot.run(DISCORD_TOKEN)
