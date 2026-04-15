import logging
import time
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from config import BOT_TOKEN, ASSISTANT_ID

# Initialize logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

class VCFightingBot:
    def __init__(self):
        self.user_data = {}  # Stores health: {user_id: health}
        self.attack_cooldown = 5  # seconds
        self.last_attack_time = {}  # {user_id: timestamp}
        self.vc_session = None
        self.sound_level = 1.25

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id not in self.user_data:
            self.user_data[user_id] = 100
            self.last_attack_time[user_id] = 0
            await update.message.reply_text("⚔️ **Welcome to the VC Battle!**\nYou have 100 HP. Use /attack to fight.")
        else:
            await update.message.reply_text(f"Welcome back! Your health is {self.user_data[user_id]}.")

    async def join_vc(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id == ASSISTANT_ID:
            self.vc_session = user_id
            await update.message.reply_text("🔊 **Assistant joining VC...** Session initialized!")
        else:
            await update.message.reply_text("❌ Only the Assistant ID can trigger VC joining.")

    async def attack(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        current_time = time.time()

        if user_id not in self.user_data:
            return await update.message.reply_text("Use /start first!")

        # Cooldown check
        if current_time - self.last_attack_time.get(user_id, 0) < self.attack_cooldown:
            return await update.message.reply_text("🕒 **Cooldown!** Wait a few seconds.")

        # Attack Logic
        self.user_data[user_id] -= 10
        self.last_attack_time[user_id] = current_time
        
        if self.user_data[user_id] <= 0:
            self.user_data[user_id] = 0
            await update.message.reply_text("💀 **You've been defeated!** Health is 0.")
        else:
            await update.message.reply_text(f"👊 **Attack successful!** Your health is now {self.user_data[user_id]}.")

    async def defend(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        if user_id in self.user_data:
            self.user_data[user_id] += 5
            await update.message.reply_text(f"🛡️ **Defended!** +5 HP. Current Health: {self.user_data[user_id]}")
        else:
            await update.message.reply_text("Use /start first!")

    async def status(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        user_id = update.effective_user.id
        hp = self.user_data.get(user_id, "Not Started")
        await update.message.reply_text(f"📊 **Current Health:** {hp}")

# Main Execution
if __name__ == '__main__':
    bot_logic = VCFightingBot()
    application = ApplicationBuilder().token(BOT_TOKEN).build()

    # Commands
    application.add_handler(CommandHandler("start", bot_logic.start))
    application.add_handler(CommandHandler("join", bot_logic.join_vc))
    application.add_handler(CommandHandler("attack", bot_logic.attack))
    application.add_handler(CommandHandler("defend", bot_logic.defend))
    application.add_handler(CommandHandler("status", bot_logic.status))

    print("Bot is running...")
    application.run_polling()
    
