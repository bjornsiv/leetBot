# leetBot# Leetify Discord Bot

A Discord bot that retrieves player and match data from the Leetify API and publishes statistics directly to Discord.

Built for small groups of friends who want quick access to CS2 performance metrics, recent matches, ratings, and player statistics without leaving Discord.

## Features

* 🎮 Fetch player data from Leetify
* 📊 Display player statistics in Discord embeds
* 🏆 View recent match history
* 🔎 Detailed latest match view (per-player stats)
* ✅ Custom `?help` using Discord's built-in help command (embed output)

## Example Commands



### Player Profile

```text
?player <player_name>
```

Displays:

* Player name
* Leetify rating
* Win rate
* Premier rank
* Faceit level
* Performance metrics

### Match History

```text
?player <player_name>
```

Displays:

* Recent matches
* Map played
* Match score
* K/D ratio
* Leetify rating
* Match date

### Latest Match (detailed)

```text
?latestmatch <player_name>
```

Displays a detailed per-player breakdown for the latest match, including K/D/A, KD, score, rating, accuracy, reaction time, damage, DPR, rounds survived, and MVPs. This command uses the Leetify v2 matches endpoint and requires a valid `LEETIFY_API_KEY`.

## Example Embed

```text
📊 Player Statistics

Player: ExamplePlayer
Premier: 18,500
Win Rate: 54.3%

Aim: 68.4
Positioning: 72.1
Utility: 61.9

Recent Matches:
🟢 Mirage (+1.24)
🔴 Ancient (-0.56)
🟢 Inferno (+0.89)
```

## Requirements

* Python 3.10+
* Discord Bot Token
* Leetify API Key (required for `?latestmatch` and to avoid rate limits)

## Installation

Clone the repository:

```bash
git clone https://github.com/yourusername/leetify-discord-bot.git
cd leetify-discord-bot
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file:

```env
DISCORD_TOKEN=your_discord_bot_token
LEETIFY_API_KEY=your_leetify_api_key
```

## Running the Bot

```bash
python main.py
```

## Commands (summary)

- `?player <name|steam64_id|steam_profile_url>` — Fetch player profile and stats.
- `?matches <name|steam64_id|steam_profile_url>` — Show recent match history (summary).
- `?latestmatch <name|steam64_id|steam_profile_url>` — Show full latest match details (per-player).
- `?help` — Show available commands (use `?help <command>` for details).

## Project Structure

```text
project/
│
├── main.py
├── support.py
├── players.csv/
├── README.md
└── .gitignore.csv/
```

## Disclaimer

This project is not affiliated with Leetify, Valve, Counter-Strike, or Discord.

All player statistics and match information are provided through the Leetify API and remain the property of their respective owners.

## License

MIT License
