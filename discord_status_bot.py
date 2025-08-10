import discord
from discord.ext import commands, tasks
import asyncio
from datetime import datetime, timedelta
import json
import os
from flask import Flask
import threading

# Bot configuration
TOKEN = os.getenv('DISCORD_TOKEN')  # Get token from Railway environment variable
TARGET_USER_ID = 1155330572932091915  # beffieweffie's user ID
MONITORED_USER_ID = None  # Will be set to your user ID when you first go offline
GUILD_ID = None  # Will be set to your server ID

# File to store offline tracking data
TRACKING_FILE = 'offline_tracking.json'

# Create Flask app for Railway keep-alive
app = Flask(__name__)

@app.route('/')
def home():
    return "Discord Bot is running!"

def run_flask():
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))

# Start Flask in background thread
flask_thread = threading.Thread(target=run_flask)
flask_thread.daemon = True
flask_thread.start()

intents = discord.Intents.default()
intents.members = True
intents.presences = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

class OfflineTracker:
    def __init__(self):
        self.tracking_data = self.load_tracking_data()
    
    def load_tracking_data(self):
        """Load tracking data from file"""
        if os.path.exists(TRACKING_FILE):
            try:
                with open(TRACKING_FILE, 'r') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_tracking_data(self):
        """Save tracking data to file"""
        with open(TRACKING_FILE, 'w') as f:
            json.dump(self.tracking_data, f, indent=2)
    
    def start_tracking(self, user_id, guild_id):
        """Start tracking a user's offline status"""
        global MONITORED_USER_ID, GUILD_ID
        MONITORED_USER_ID = user_id
        GUILD_ID = guild_id
        
        self.tracking_data = {
            'monitored_user_id': user_id,
            'guild_id': guild_id,
            'last_seen': None,
            'offline_since': None,
            'message_sent': False
        }
        self.save_tracking_data()
        print(f"Started tracking user {user_id} in guild {guild_id}")
    
    def update_status(self, user_id, status):
        """Update user's current status"""
        if user_id != MONITORED_USER_ID:
            return
        
        current_time = datetime.utcnow().isoformat()
        
        if status == discord.Status.offline:
            if not self.tracking_data.get('offline_since'):
                self.tracking_data['offline_since'] = current_time
                self.tracking_data['message_sent'] = False
                print(f"User {user_id} went offline at {current_time}")
        else:
            # User is online
            self.tracking_data['last_seen'] = current_time
            self.tracking_data['offline_since'] = None
            self.tracking_data['message_sent'] = False
            print(f"User {user_id} is online with status: {status}")
        
        self.save_tracking_data()
    
    def should_send_message(self):
        """Check if we should send the offline message"""
        if not self.tracking_data.get('offline_since'):
            return False
        
        if self.tracking_data.get('message_sent'):
            return False
        
        offline_time = datetime.fromisoformat(self.tracking_data['offline_since'])
        current_time = datetime.utcnow()
        
        # Check if offline for more than 1 day
        return (current_time - offline_time) > timedelta(days=1)
    
    def mark_message_sent(self):
        """Mark that the message has been sent"""
        self.tracking_data['message_sent'] = True
        self.save_tracking_data()

# Initialize offline tracker
tracker = OfflineTracker()

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')
    
    # Load tracking data if it exists
    if tracker.tracking_data:
        global MONITORED_USER_ID, GUILD_ID
        MONITORED_USER_ID = tracker.tracking_data.get('monitored_user_id')
        GUILD_ID = tracker.tracking_data.get('guild_id')
        if MONITORED_USER_ID and GUILD_ID:
            print(f"Resumed tracking user {MONITORED_USER_ID} in guild {GUILD_ID}")
    
    # Start the status check loop
    check_offline_status.start()

@bot.event
async def on_member_update(before, after):
    """Called when a member's status changes"""
    if before.status != after.status:
        tracker.update_status(after.id, after.status)

@bot.command(name='starttracking')
async def start_tracking(ctx, user_id: int):
    """Start tracking a user's offline status"""
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("You need administrator permissions to use this command.")
        return
    
    tracker.start_tracking(user_id, ctx.guild.id)
    await ctx.send(f"Started tracking user {user_id} for offline status.")

@bot.command(name='stoptracking')
async def stop_tracking(ctx):
    """Stop tracking offline status"""
    if not ctx.author.guild_permissions.administrator:
        await ctx.send("You need administrator permissions to use this command.")
        return
    
    global MONITORED_USER_ID, GUILD_ID
    MONITORED_USER_ID = None
    GUILD_ID = None
    
    # Clear tracking file
    if os.path.exists(TRACKING_FILE):
        os.remove(TRACKING_FILE)
    
    await ctx.send("Stopped tracking offline status.")

@bot.command(name='ping')
async def ping(ctx):
    """Simple test command to check if bot is working"""
    await ctx.send("Pong! Bot is working!")

@bot.command(name='status')
async def check_status(ctx):
    """Check current tracking status"""
    if not tracker.tracking_data:
        await ctx.send("No user is currently being tracked.")
        return
    
    user_id = tracker.tracking_data.get('monitored_user_id')
    offline_since = tracker.tracking_data.get('offline_since')
    message_sent = tracker.tracking_data.get('message_sent')
    
    if offline_since:
        offline_time = datetime.fromisoformat(offline_since)
        current_time = datetime.utcnow()
        duration = current_time - offline_time
        
        status_msg = f"User {user_id} has been offline for {duration}"
        if message_sent:
            status_msg += " (message already sent)"
        else:
            status_msg += " (message not sent yet)"
        
        await ctx.send(status_msg)
    else:
        await ctx.send(f"User {user_id} is currently online.")

@tasks.loop(minutes=5)  # Check every 5 minutes
async def check_offline_status():
    """Check if we should send the offline message"""
    if not tracker.should_send_message():
        return
    
    try:
        # Get the target user
        target_user = await bot.fetch_user(TARGET_USER_ID)
        if not target_user:
            print(f"Could not find user with ID {TARGET_USER_ID}")
            return
        
        # Send the message
        await target_user.send("Your the best")
        print(f"Sent offline message to {target_user.name}")
        
        # Mark message as sent
        tracker.mark_message_sent()
        
    except Exception as e:
        print(f"Error sending offline message: {e}")

@check_offline_status.before_loop
async def before_check_offline_status():
    """Wait until bot is ready before starting the loop"""
    await bot.wait_until_ready()

# Run the bot
if __name__ == "__main__":
    print("Starting Discord Status Bot...")
    print("Make sure to:")
    print("1. Replace 'YOUR_BOT_TOKEN_HERE' with your actual bot token")
    print("2. Use !starttracking <your_user_id> to begin tracking")
    print("3. Ensure the bot has the necessary permissions in your server")
    
    bot.run(TOKEN)
