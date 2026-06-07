import discord
from discord.ext import commands
import aiohttp
import os
from dotenv import load_dotenv
import csv
from datetime import datetime
from statistics import mean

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
                    # Process and display match data
                else:
                    await ctx.send(f"Error fetching match data. Status: {response.status}")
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
        


def create_player_embed(data: dict) -> discord.Embed:
    ranks = data.get("ranks", {})
    rating = data.get("rating", {})
    stats = data.get("stats", {})
    recent_matches = data.get("recent_matches", [])

    embed = discord.Embed(
        title=f"🎮 {data.get('name', 'Unknown Player')}",
        description=f"Steam ID: `{data.get('steam64_id', 'N/A')}`",
        color=discord.Color.blue()
    )

    # Profile
    embed.add_field(
        name="Profile",
        value=(
            f"**Premier:** {ranks.get('premier', 'N/A')}\n"
            f"**Faceit:** {ranks.get('faceit', 'N/A')}\n"
            f"**Winrate:** {data.get('winrate', 0) * 100:.1f}%\n"
            f"**Matches:** {data.get('total_matches', 0)}"
        ),
        inline=False
    )

    # Ratings
    embed.add_field(
        name="Ratings",
        value=(
            f"🎯 Aim: {rating.get('aim', 0):.1f}\n"
            f"📍 Positioning: {rating.get('positioning', 0):.1f}\n"
            f"💣 Utility: {rating.get('utility', 0):.1f}\n"
            f"🤝 Clutch: {rating.get('clutch', 0):.2f}"
        ),
        inline=True
    )

    # Performance
    embed.add_field(
        name="Performance",
        value=(
            f"⚡ Reaction: {stats.get('reaction_time_ms', 0):.0f} ms\n"
            f"🎯 HS Accuracy: {stats.get('accuracy_head', 0):.1f}%\n"
            f"🔫 Spray Accuracy: {stats.get('spray_accuracy', 0):.1f}%\n"
            f"👀 Enemy Spotted Accuracy: {stats.get('accuracy_enemy_spotted', 0):.1f}%"
        ),
        inline=True
    )

    # Recent matches
    recent_text = []

    for match in recent_matches[:5]:
        outcome = {
            "win": "🟢",
            "loss": "🔴",
            "tie": "🟡"
        }.get(match.get("outcome"), "⚪")

        score = match.get("score", [0, 0])

        recent_text.append(
            f"{outcome} **{match.get('map_name')}** "
            f"({score[0]}-{score[1]}) "
            f"`{match.get('leetify_rating', 0):+.3f}`"
        )

    embed.add_field(
        name="Recent Matches",
        value="\n".join(recent_text) if recent_text else "No matches found",
        inline=False
    )

    # Footer
    first_match = data.get("first_match_date")
    if first_match:
        try:
            dt = datetime.fromisoformat(first_match.replace("Z", "+00:00"))
            embed.set_footer(
                text=f"First tracked match: {dt.strftime('%Y-%m-%d')}"
            )
        except Exception:
            pass

    return embed

def create_match_history_embed(matches: list) -> discord.Embed:
    if not matches:
        return discord.Embed(
            title="Match History",
            description="No matches found.",
            color=discord.Color.red()
        )

    ratings = []
    kd_ratios = []
    reaction_times = []

    for match in matches:
        if not match.get("stats"):
            continue

        stats = match["stats"][0]

        ratings.append(stats.get("leetify_rating", 0))
        kd_ratios.append(stats.get("kd_ratio", 0))
        reaction_times.append(stats.get("reaction_time", 0))

    embed = discord.Embed(
        title="📊 Recent Match History",
        color=discord.Color.blue(),
        timestamp=datetime.utcnow()
    )

    embed.add_field(
        name="Overview",
        value=(
            f"Matches: **{len(matches)}**\n"
            f"Avg Rating: **{mean(ratings):+.3f}**\n"
            f"Avg K/D: **{mean(kd_ratios):.2f}**\n"
            f"Avg Reaction: **{mean(reaction_times):.3f}s**"
        ),
        inline=False
    )

    recent_lines = []

    for match in matches[:5]:
        stats = match["stats"][0]

        score_a = match["team_scores"][0]["score"]
        score_b = match["team_scores"][1]["score"]

        rating = stats.get("leetify_rating", 0)
        kd = stats.get("kd_ratio", 0)

        result_emoji = "🟢" if rating > 0 else "🔴"

        recent_lines.append(
            f"{result_emoji} **{match['map_name']}** "
            f"`{score_a}-{score_b}` "
            f"Rating `{rating:+.3f}` "
            f"KD `{kd:.2f}`"
        )

    embed.add_field(
        name="Latest Matches",
        value="\n".join(recent_lines),
        inline=False
    )

    newest = matches[0].get("finished_at")
    if newest:
        embed.set_footer(text=f"Latest match: {newest}")

    return embed


if __name__ == '__main__':
    bot.run(DISCORD_TOKEN)
