# Discord Status Bot

This Discord bot monitors a user's online status and automatically sends a message to a specified user when the monitored user has been offline for more than 1 day.

## Features

- Monitors a user's Discord online/offline status
- Automatically sends "Your the best" message to beffieweffie (ID: 1155330572932091915) when you've been offline for more than 1 day
- Persistent tracking that survives bot restarts
- Admin commands to start/stop tracking and check status
- Configurable monitoring parameters

## Setup Instructions

### 1. Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" section and click "Add Bot"
4. Copy the bot token (you'll need this later)
5. Under "Privileged Gateway Intents", enable:
   - Presence Intent
   - Server Members Intent
6. Save your changes

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the Bot

1. Open `discord_status_bot.py`
2. Replace `'YOUR_BOT_TOKEN_HERE'` with your actual bot token
3. The target user ID is already set to beffieweffie (1155330572932091915)

### 4. Invite Bot to Your Server

1. Go to the "OAuth2" → "URL Generator" section in your Discord app
2. Select scopes: `bot` and `applications.commands`
3. Select bot permissions:
   - Read Messages/View Channels
   - Send Messages
   - Read Message History
   - Use Slash Commands
4. Copy the generated URL and open it in your browser
5. Select your server and authorize the bot

### 5. Run the Bot

```bash
python discord_status_bot.py
```

## Usage

### Commands

- `!starttracking <user_id>` - Start tracking a user's offline status (Admin only)
- `!stoptracking` - Stop tracking offline status (Admin only)
- `!status` - Check current tracking status

### Starting Tracking

1. Find your Discord user ID (right-click your username and select "Copy ID")
2. In any channel where the bot can see, type: `!starttracking <your_user_id>`
3. The bot will start monitoring your online status

### How It Works

1. The bot monitors your Discord status changes
2. When you go offline, it starts a timer
3. If you remain offline for more than 24 hours, it automatically sends "Your the best" to beffieweffie
4. The message is only sent once per offline period
5. When you come back online, the timer resets

## Configuration

You can modify these settings in the code:

- `TARGET_USER_ID` - The user who receives the message (currently set to beffieweffie)
- Check interval - Currently set to 5 minutes (modify the `@tasks.loop(minutes=5)` decorator)
- Offline duration - Currently set to 1 day (modify the `timedelta(days=1)` in `should_send_message()`)

## Troubleshooting

### Bot Not Responding
- Check if the bot token is correct
- Ensure the bot has the necessary permissions in your server
- Verify that Presence Intent and Server Members Intent are enabled

### Status Not Updating
- Make sure the bot is in the same server as the user you're tracking
- Check that the bot has permission to view member statuses

### Message Not Sending
- Verify that beffieweffie's user ID is correct
- Check if the bot can send direct messages to the user
- Look at the console output for any error messages

## Files

- `discord_status_bot.py` - Main bot code
- `requirements.txt` - Python dependencies
- `offline_tracking.json` - Persistent tracking data (created automatically)
- `README.md` - This file

## Security Notes

- Keep your bot token private and never share it
- The bot only tracks status changes and sends one message per offline period
- All tracking data is stored locally in `offline_tracking.json`
- Only administrators can start/stop tracking

## Support

If you encounter any issues:
1. Check the console output for error messages
2. Verify all setup steps were completed correctly
3. Ensure the bot has the necessary permissions
4. Check that the target user ID is correct
