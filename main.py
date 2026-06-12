import discord
from discord.ext import commands
import aiohttp
import os
from typing import Optional
from dotenv import load_dotenv

from support import getSteamId, create_player_embed, create_match_history_embed, find_match_id, create_latest_match_embed


load_dotenv()

DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
LEETIFY_API_KEY = os.getenv('LEETIFY_API_KEY')
LEETIFY_API_URL = "https://api-public.cs-prod.leetify.com/v3"
LEETIFY_API_URL_V2 = "https://api-public.cs-prod.leetify.com/v2"


def get_leetify_headers():
    headers = {}
    if LEETIFY_API_KEY:
        headers["Authorization"] = f"Bearer {LEETIFY_API_KEY}"
        headers["x-api-key"] = LEETIFY_API_KEY
    return headers


class MyHelp(commands.HelpCommand):
    def get_command_signature(self, command: commands.Command) -> str:
        sig = f" {command.signature}" if getattr(command, 'signature', None) else ""
        return f"?{command.name}{sig}"

    async def send_bot_help(self, mapping):
        embed = discord.Embed(title="LeetBot Commands", color=discord.Color.blue())
        embed.set_footer(text="Use ?help <command> for details")

        for cog, commands_list in mapping.items():
            filtered = await self.filter_commands(commands_list, sort=True)
            for command in filtered:
                embed.add_field(name=self.get_command_signature(command), value=command.help or "No description.", inline=False)

        destination = self.get_destination()
        await destination.send(embed=embed)

    async def send_command_help(self, command):
        embed = discord.Embed(title=f"Help: ?{command.name}", color=discord.Color.green())
        embed.add_field(name="Description", value=command.help or "No description.", inline=False)
        embed.add_field(name="Usage", value=self.get_command_signature(command), inline=False)
        destination = self.get_destination()
        await destination.send(embed=embed)

    async def send_cog_help(self, cog):
        commands_list = await self.filter_commands(cog.get_commands(), sort=True)
        embed = discord.Embed(title=f"{cog.qualified_name} Commands", color=discord.Color.blue())
        for command in commands_list:
            embed.add_field(name=self.get_command_signature(command), value=command.help or "No description.", inline=False)
        destination = self.get_destination()
        await destination.send(embed=embed)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='?', intents=intents)
bot.help_command = MyHelp()

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')




@bot.command(name='player', help='Fetch player stats from Leetify. Usage: ?player <player_name|steam64_id|steam_profile_url>\nExample: ?player https://steamcommunity.com/id/Looxboi/')
async def get_leetify_stats(ctx, user_id: str):
    """Fetch player stats from Leetify API"""
    async with aiohttp.ClientSession() as session:
        try:
            print(f'Fetching stats for user_id: {user_id}')
            newUserId = await getSteamId(user_id, session)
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

@bot.command(name='matches', help='Get latest matches for a player. Usage: ?matches <player_name|steam64_id|steam_profile_url>\nShows a brief match history.')
async def get_latest_matches(ctx, user_id: str):
    """Fetch latest matches from Leetify API"""
    async with aiohttp.ClientSession() as session:
        try:
            print(f'Fetching stats for user_id: {user_id}')
            newUserId = await getSteamId(user_id, session)
            print(f'New user ID: {newUserId}')

            url = f"{LEETIFY_API_URL}/profile/matches?steam64_id={newUserId}"
            headers = get_leetify_headers()
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    embed = create_match_history_embed(data)
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"Error fetching match data. Status: {response.status}")
        except Exception as e:
            await ctx.send(f"Error: {str(e)}")


@bot.command(name='latestmatch', help='Show detailed info for the latest match (all players). Usage: ?latestmatch <player_name|steam64_id|steam_profile_url>\nRequires LEETIFY_API_KEY set in .env')
async def get_latest_match(ctx, user_id: str):
    """Fetch the latest match details from Leetify API"""
    async with aiohttp.ClientSession() as session:
        try:
            print(f'Fetching latest match for user_id: {user_id}')
            newUserId = await getSteamId(user_id, session)
            print(f'New user ID: {newUserId}')

            list_url = f"{LEETIFY_API_URL}/profile/matches?steam64_id={newUserId}"
            headers = get_leetify_headers()
            async with session.get(list_url, headers=headers) as response:
                if response.status != 200:
                    await ctx.send(f"Error fetching match list. Status: {response.status}")
                    return

                data = await response.json()

            matches = data if isinstance(data, list) else data.get("matches", [])
            if not matches:
                await ctx.send("No recent matches found for that player.")
                return

            latest = matches[0]
            game_id = find_match_id(latest)
            if not game_id:
                await ctx.send("Could not determine latest match ID from the Leetify response.")
                return

            detail_url = f"{LEETIFY_API_URL_V2}/matches/{game_id}"
            async with session.get(detail_url, headers=headers) as response:
                if response.status == 200:
                    detail_data = await response.json()
                    embed = create_latest_match_embed(detail_data)
                    await ctx.send(embed=embed)
                else:
                    await ctx.send(f"Error fetching latest match details. Status: {response.status}")
        except Exception as e:
            await ctx.send(f"Error: {str(e)}")


if __name__ == '__main__':
    bot.run(DISCORD_TOKEN)
