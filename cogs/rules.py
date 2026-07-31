import discord
from discord.ext import commands

from utils.gemini_client import generate_rules, GeminiError

VALID_LEVELS = {
    "thấp": ("🟢", "Nhẹ nhàng"),
    "trung bình": ("🟡", "Trung bình"),
    "cao": ("🔴", "Nghiêm khắc"),
}


class Rules(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @commands.command(name="rules")
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(embed_links=True, send_messages=True)
    async def rules(
        self,
        ctx: commands.Context,
        level: str,
        channel: discord.TextChannel = None,
        *,
        note: str = "",
    ):
        """Tạo nội quy server bằng AI (Gemini) theo 3 mức độ.

        Cú pháp: !rules <thấp|trung bình|cao> [#kênh] [ghi chú thêm]
        Ví dụ:
          !rules thấp #rules
          !rules cao #rules server game bắn súng, không cho quảng cáo
        """
        level_key = level.lower().strip()
        if level_key not in VALID_LEVELS:
            await ctx.send(
                "⚠️ Mức độ không hợp lệ. Chọn một trong: `thấp`, `trung bình`, `cao`\n"
                "Ví dụ: `!rules trung bình #rules`"
            )
            return

        target_channel = channel or ctx.channel

        thinking = await ctx.send(f"🤖 Đang tạo nội quy mức **{level_key}** bằng Gemini AI...")

        try:
            content = await generate_rules(level_key, ctx.guild.name, extra_context=note)
        except GeminiError as e:
            await thinking.edit(content=f"❌ Lỗi khi gọi Gemini API: `{e}`")
            return
        except Exception as e:
            await thinking.edit(content=f"❌ Lỗi không xác định: `{e}`")
            return

        emoji, label = VALID_LEVELS[level_key]

        embed = discord.Embed(
            title=f"{emoji} NỘI QUY SERVER — Mức độ: {label}",
            description=content[:4000],
            color=self._color_for_level(level_key),
        )
        embed.set_footer(text=f"Được tạo bởi Gemini AI • Yêu cầu bởi {ctx.author.display_name}")

        try:
            await target_channel.send(embed=embed)
        except discord.Forbidden:
            await thinking.edit(
                content=f"❌ Bot không có quyền gửi tin nhắn vào {target_channel.mention}"
            )
            return

        await thinking.edit(
            content=f"✅ Đã tạo và đăng nội quy (mức **{level_key}**) vào {target_channel.mention}"
        )

    @staticmethod
    def _color_for_level(level: str) -> discord.Color:
        return {
            "thấp": discord.Color.green(),
            "trung bình": discord.Color.gold(),
            "cao": discord.Color.red(),
        }.get(level, discord.Color.blurple())


async def setup(bot: commands.Bot):
    await bot.add_cog(Rules(bot))
  
