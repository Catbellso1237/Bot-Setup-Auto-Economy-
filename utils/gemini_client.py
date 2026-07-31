import os
import aiohttp

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")
GEMINI_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent"
)

# Prompt gốc cho từng mức độ nghiêm khắc của rules
LEVEL_PROMPTS = {
    "thấp": (
        "Hãy soạn bộ Rules (nội quy) cho một server Discord với mức độ NHẸ NHÀNG, "
        "thân thiện, tối giản. Chỉ tập trung vào các quy tắc cơ bản nhất: tôn trọng "
        "lẫn nhau, không spam quá đà, không NSFW công khai. Giọng văn vui vẻ, gần gũi, "
        "không quá cứng nhắc. Không cần hình phạt chi tiết."
    ),
    "trung bình": (
        "Hãy soạn bộ Rules (nội quy) cho một server Discord với mức độ TRUNG BÌNH, "
        "cân bằng giữa thân thiện và kỷ luật. Bao gồm các quy tắc về hành vi, spam, "
        "quảng cáo, NSFW, tôn trọng thành viên/staff, và có nêu ngắn gọn hình phạt "
        "(nhắc nhở -> mute -> kick -> ban) cho vi phạm lặp lại."
    ),
    "cao": (
        "Hãy soạn bộ Rules (nội quy) cho một server Discord với mức độ NGHIÊM KHẮC, "
        "chuyên nghiệp, chi tiết. Bao gồm đầy đủ: hành vi ứng xử, cấm spam/raid/nuke, "
        "cấm quảng cáo, cấm NSFW/nội dung nhạy cảm, cấm phát tán thông tin cá nhân, "
        "quy định về giọng nói/voice chat, quy trình xử lý vi phạm rõ ràng theo từng "
        "cấp độ (cảnh cáo 1/2/3 -> mute -> kick -> ban vĩnh viễn), và tuyên bố staff "
        "có quyền quyết định cuối cùng."
    ),
}


class GeminiError(Exception):
    pass


async def generate_rules(level: str, server_name: str, extra_context: str = "") -> str:
    """Gọi Gemini API để tạo nội dung rules theo mức độ (thấp / trung bình / cao)."""
    if not GEMINI_API_KEY:
        raise GeminiError("Chưa cấu hình GEMINI_API_KEY trong file .env")

    level = level.lower().strip()
    if level not in LEVEL_PROMPTS:
        raise GeminiError("Mức độ không hợp lệ. Chọn: thấp / trung bình / cao")

    base_prompt = LEVEL_PROMPTS[level]
    full_prompt = (
        f"{base_prompt}\n\n"
        f"Tên server: {server_name}\n"
        f"{('Ghi chú thêm: ' + extra_context) if extra_context else ''}\n\n"
        "Yêu cầu định dạng: trả lời bằng tiếng Việt, dùng markdown Discord "
        "(dùng ## cho tiêu đề mục, gạch đầu dòng cho từng điều), độ dài vừa phải "
        "(khoảng 200-400 từ), KHÔNG thêm lời dẫn hay giải thích ngoài nội dung rules."
    )

    payload = {
        "contents": [{"parts": [{"text": full_prompt}]}],
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 1024,
        },
    }

    async with aiohttp.ClientSession() as session:
        async with session.post(
            f"{GEMINI_URL}?key={GEMINI_API_KEY}",
            json=payload,
            timeout=aiohttp.ClientTimeout(total=30),
        ) as resp:
            data = await resp.json()
            if resp.status != 200:
                err_msg = data.get("error", {}).get("message", str(data))
                raise GeminiError(f"Gemini API lỗi ({resp.status}): {err_msg}")

    try:
        candidates = data["candidates"]
        text = candidates[0]["content"]["parts"][0]["text"]
        return text.strip()
    except (KeyError, IndexError):
        raise GeminiError("Không nhận được nội dung hợp lệ từ Gemini API.")
  
