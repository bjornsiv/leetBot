# leetBot# Leetify Discord Bot

A Discord bot that retrieves player and match data from the Leetify API and publishes statistics directly to Discord.

Built for small groups of friends who want quick access to CS2 performance metrics, recent matches, ratings, and player statistics without leaving Discord.

## Features

* 🎮 Fetch player data from Leetify
* 📊 Display player statistics in Discord embeds
* 🏆 View recent match history
* 🤖 Discord slash command support

## Example Commands



### Player Profile

```text
/profile <steam_id>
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
/matches <steam_id>
```

Displays:

* Recent matches
* Map played
* Match score
* K/D ratio
* Leetify rating
* Match date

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
* Leetify API Key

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

## Project Structure

```text
project/
│
├── main.py
├── config.py
├── services/
│   └── leetify_api.py
│
├── embeds/
│   ├── profile_embed.py
│   └── match_embed.py
│
├── commands/
│   ├── profile.py
│   └── matches.py
│
└── utils/
    └── helpers.py
```

## Technologies

* Python
* discord.py
* Leetify API
* AsyncIO
* Requests / aiohttp

## Future Improvements

* Player comparison commands
* Match trend analysis
* Rank progression tracking
* Scheduled daily/weekly reports
* Database storage
* Leaderboards
* Faceit integration

## Disclaimer

This project is not affiliated with Leetify, Valve, Counter-Strike, or Discord.

All player statistics and match information are provided through the Leetify API and remain the property of their respective owners.

## License

MIT License
