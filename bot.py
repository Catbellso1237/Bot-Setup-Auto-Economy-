import os
import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
PREFIX = os.getenv("BOT_PREFIX", "!")

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix=PREFIX, intents=intents, help_command=commands.DefaultHelpCommand())


@bot.event
async def on_ready():
    print(f"[OK] Đăng nhập với tên: {bot.user} (ID: {bot.user.id})")
    print(f"[OK] Prefix: {PREFIX}")
    print("------")


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(f"⚠️ Thiếu tham số. Dùng `{PREFIX}help {ctx.command}` để xem cách dùng.")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("⚠️ Bạn không có quyền dùng lệnh này.")
    elif isinstance(error, commands.BotMissingPermissions):
        await ctx.send(f"⚠️ Bot thiếu quyền: {', '.join(error.missing_permissions)}")
    elif isinstance(error, commands.CommandNotFound):
        return
    else:
        await ctx.send(f"❌ Có lỗi xảy ra: `{error}`")
        raise error


async def main():
    if not TOKEN:
        print("[LỖI] Không tìm thấy DISCORD_TOKEN trong file .env")
        return

    async with bot:
        await bot.load_extension("cogs.setup")
        await bot.load_extension("cogs.rules")
        await bot.load_extension("cogs.economy")
        await bot.start(TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
