import csv
import os
import re
from datetime import datetime
from statistics import mean
import aiohttp
import discord


async def resolve_vanity_url(identifier: str, steam_api_key: str, session: aiohttp.ClientSession | None = None) -> str:
    url = "https://api.steampowered.com/ISteamUser/ResolveVanityURL/v1/"
    params = {
        "key": steam_api_key,
        "vanityurl": identifier,
    }
    close_session = session is None
    if close_session:
        session = aiohttp.ClientSession()

    try:
        async with session.get(url, params=params) as response:
            if response.status != 200:
                raise ValueError(f"Failed to resolve Steam vanity URL '{identifier}' (HTTP {response.status})")
            data = await response.json()
            response_data = data.get("response", {})
            if response_data.get("success") != 1 or "steamid" not in response_data:
                raise ValueError(f"Could not resolve Steam vanity URL '{identifier}'.")
            return response_data["steamid"]
    finally:
        if close_session and session is not None:
            await session.close()


async def getSteamId(arg, session: aiohttp.ClientSession | None = None):
    if not arg:
        return arg

    text = arg.strip()

    profile_match = re.search(r"steamcommunity\.com/(profiles|id)/([^/?]+)", text, re.IGNORECASE)
    if profile_match:
        identifier = profile_match.group(2)
        if identifier.isdigit():
            return identifier
        text = identifier

    if text.isdigit() and len(text) >= 16:
        return text

    newArg = text.lower()
    try:
        with open('players.csv', newline='') as csvfile:
            csvreader = csv.reader(csvfile)
            for row in csvreader:
                if row and row[0].lower() == newArg:
                    return row[1]
    except FileNotFoundError:
        pass

    if profile_match:
        steam_api_key = os.getenv("STEAM_API_KEY")
        if not steam_api_key:
            raise ValueError("Steam profile URLs require STEAM_API_KEY to resolve vanity names. Set STEAM_API_KEY in your .env.")
        return await resolve_vanity_url(text, steam_api_key, session)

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

def find_match_id(match: dict):
    for key in ("id", "game_id", "match_id", "_id", "gameId", "matchId", "game_uuid", "uuid"):
        value = match.get(key)
        if value:
            return str(value)
    return None


def create_latest_match_embed(match: dict) -> discord.Embed:
    map_name = match.get("map_name") or match.get("map") or "Unknown map"
    finished_at = match.get("finished_at") or match.get("ended_at") or match.get("date")
    duration = match.get("duration") or match.get("match_duration") or match.get("game_duration")
    team_scores = match.get("team_scores", [])

    description_lines = []
    if team_scores and len(team_scores) >= 2:
        score_a = team_scores[0].get("score")
        score_b = team_scores[1].get("score")
        if score_a is not None and score_b is not None:
            description_lines.append(f"Score: **{score_a}-{score_b}**")

    if duration:
        description_lines.append(f"Duration: **{duration}**")
    if finished_at:
        description_lines.append(f"Finished: **{finished_at}**")

    match_id = find_match_id(match)
    if match_id:
        description_lines.append(f"Match ID: `{match_id}`")

    embed = discord.Embed(
        title=f"🎯 Latest Match on {map_name}",
        description="\n".join(description_lines) if description_lines else None,
        color=discord.Color.blue(),
        timestamp=datetime.utcnow()
    )

    stats_list = match.get("stats") or match.get("players") or []
    if stats_list and isinstance(stats_list, list):
        score_by_team = {team.get("team_number"): team.get("score") for team in team_scores if team.get("team_number") is not None}
        teams = {}
        for player in stats_list:
            team_key = player.get("initial_team_number") or player.get("team_number") or player.get("team") or player.get("team_id")
            if team_key is None:
                team_key = 0
            teams.setdefault(team_key, []).append(player)

        for team_number in sorted(teams.keys()):
            team_score = score_by_team.get(team_number)
            team_label = f"Team {team_number}"
            if team_score is not None:
                team_label += f" — {team_score}"

            embed.add_field(name=team_label, value="\u200b", inline=False)

            for player in sorted(teams[team_number], key=lambda p: p.get("total_kills", 0), reverse=True):
                name = player.get("name") or player.get("display_name") or player.get("steam64_id") or "Unknown"
                kills = player.get("total_kills") or player.get("kills") or 0
                deaths = player.get("total_deaths") or player.get("deaths") or 0
                assists = player.get("total_assists") or player.get("assists") or 0
                kd = player.get("kd_ratio")
                rating = player.get("leetify_rating")
                score = player.get("score")
                total_damage = player.get("total_damage")
                rounds_survived = player.get("rounds_survived")
                rounds_count = player.get("rounds_count")
                accuracy = player.get("accuracy")
                spray_accuracy = player.get("spray_accuracy")
                reaction = player.get("reaction_time")
                mvps = player.get("mvps")
                dpr = player.get("dpr")

                lines = []
                primary = []
                if kills is not None and deaths is not None:
                    primary.append(f"K/D/A {kills}/{deaths}/{assists}")
                if kd is not None:
                    primary.append(f"KD {kd:.2f}")
                if score is not None:
                    primary.append(f"Score {score}")
                if rating is not None:
                    primary.append(f"Rating {rating:+.3f}")
                if primary:
                    lines.append(" • ".join(primary))

                secondary = []
                if accuracy is not None:
                    secondary.append(f"Acc {accuracy * 100:.1f}%")
                if spray_accuracy is not None:
                    secondary.append(f"Spray {spray_accuracy * 100:.1f}%")
                if reaction is not None:
                    secondary.append(f"R {reaction:.3f}s")
                if mvps is not None:
                    secondary.append(f"MVPs {mvps}")
                if secondary:
                    lines.append(" • ".join(secondary))

                tertiary = []
                if total_damage is not None:
                    tertiary.append(f"Dmg {total_damage}")
                if dpr is not None:
                    tertiary.append(f"DPR {dpr:.2f}")
                if rounds_survived is not None and rounds_count is not None:
                    tertiary.append(f"Rounds {rounds_survived}/{rounds_count}")
                if tertiary:
                    lines.append(" • ".join(tertiary))

                embed.add_field(
                    name=name,
                    value="\n".join(lines) if lines else "No stats available",
                    inline=True
                )
    else:
        embed.add_field(
            name="Players",
            value="No player data available",
            inline=False
        )

    return embed
