# Chúng Tôi giới Thiệu Bot (CWC Introduce)
### Discord Setup + Economy Bot (v2.0)
Bot Discord 2-trong-1:
1. **Setup Bot** — tự động tạo danh mục/kênh, tùy chỉnh tên, tạo Rules bằng Gemini AI (3 mức độ)
2. **Economy Bot** — hệ thống tiền tệ đầy đủ: ví/ngân hàng, daily, work, rob, shop, leaderboard

Dữ liệu economy được lưu vào SQLite (`data/economy.db`) nên **không mất khi restart bot**.

---

## 🛠️ Nhóm lệnh Setup

| Lệnh | Mô tả |
|---|---|
| `!setup` | Tự động tạo toàn bộ danh mục + kênh theo template trong `config.json` |
| `!addcategory <tên>` | Tạo 1 danh mục mới |
| `!addchannel <tên> [text\|voice] [danh_mục]` | Tạo 1 kênh mới |
| `!renamechannel #kênh <tên_mới>` | Đổi tên kênh |
| `!renamecategory TÊN CŨ \| TÊN MỚI` | Đổi tên danh mục |
| `!rules <thấp\|trung bình\|cao> [#kênh] [ghi chú]` | AI (Gemini) tạo nội quy, đăng vào kênh chỉ định |

Tất cả lệnh trên yêu cầu quyền **Administrator**.

## 💰 Nhóm lệnh Economy

| Lệnh | Mô tả |
|---|---|
| `!balance [@user]` (`!bal`) | Xem số dư ví + ngân hàng |
| `!daily` | Nhận thưởng hàng ngày — **lần đầu: 10.000.000 🪙**, từ lần 2 trở đi: ngẫu nhiên 10.000–20.000 🪙 (hồi 24h) |
| `!work` | Đi làm kiếm tiền ngẫu nhiên (50–250 🪙, hồi 1h) |
| `!deposit <số\|all>` (`!dep`) | Gửi tiền vào ngân hàng (an toàn, không bị rob) |
| `!withdraw <số\|all>` (`!with`) | Rút tiền từ ngân hàng về ví |
| `!pay @user <số>` | Chuyển tiền cho người khác |
| `!rob @user` | Cướp tiền trong ví người khác (40% thành công, hồi 3h, thất bại sẽ bị phạt) |
| `!shop` | Xem cửa hàng vật phẩm |
| `!buy <tên vật phẩm>` | Mua vật phẩm |
| `!inventory [@user]` (`!inv`) | Xem túi đồ |
| `!leaderboard` (`!lb`, `!top`) | Bảng xếp hạng giàu nhất server |

> ⚠️ Bản v2.1 đã **bỏ toàn bộ lệnh admin chỉnh tiền** (`addmoney`/`removemoney`/`resetbalance`)
> để tránh mất cân bằng kinh tế server — không ai (kể cả admin) có thể tự bơm tiền qua lệnh nữa.
> Cách duy nhất để kiếm tiền là `!daily`, `!work`, `!rob`, hoặc `!pay` từ người khác.

> 💡 Mẹo: gửi tiền vào ngân hàng bằng `!deposit all` để tránh bị `!rob` mất tiền,
> vì lệnh rob chỉ lấy được tiền trong **ví**, không đụng được **ngân hàng**.

---

## Bước 1: Tạo bot Discord

1. Vào https://discord.com/developers/applications → **New Application**
2. Tab **Bot** → **Reset Token** → copy Token
3. Bật **MESSAGE CONTENT INTENT** (bắt buộc vì dùng prefix command)
4. Tab **OAuth2 → URL Generator**, chọn scope `bot`, quyền:
   `Manage Channels`, `Send Messages`, `Embed Links`, `Read Message History`
5. Dùng link tạo ra để mời bot vào server

## Bước 2: Lấy Gemini API Key (dùng cho lệnh `!rules`)

Vào https://aistudio.google.com/app/apikey → tạo API Key miễn phí.

## Bước 3: Cấu hình `.env`

File `.env.example` chỉ là **bản mẫu** — bạn cần tạo file `.env` thật (copy từ mẫu rồi điền token/api key vào) thì bot mới đọc được. Việc này làm được **ngay trên cả 3 môi trường**, không cần công cụ gì thêm ngoài terminal có sẵn:

**📱 Termux:**
```bash
cp .env.example .env
nano .env        # sửa xong: Ctrl+X → Y → Enter để lưu
```

**💻 GitHub Codespaces:**
```bash
cp .env.example .env
```
Sau đó mở file `.env` bằng chính editor của Codespaces (bấm vào file trong panel bên trái, sửa trực tiếp như VS Code, Ctrl+S để lưu) — không cần dùng `nano`.

**🪟 Windows CMD:**
```cmd
copy .env.example .env
notepad .env
```
Sửa xong trong Notepad, bấm **Save** (Ctrl+S) rồi đóng lại.

Nội dung cần điền giống nhau ở cả 3 nơi:
```
DISCORD_TOKEN=token_bot_của_bạn
BOT_PREFIX=!
GEMINI_API_KEY=api_key_gemini_của_bạn
GEMINI_MODEL=gemini-1.5-flash
```

⚠️ File `.env` chứa token thật nên **không được commit/push lên GitHub** — file `.gitignore` đã tự động loại trừ nó, bạn không cần làm gì thêm. Nếu bạn upload từng file qua GitHub web (không dùng git), nhớ đừng tạo file `.env` trên repo, chỉ giữ `.env.example` (không chứa token thật) là đủ.

Có thể chỉnh sửa thêm:
- `config.json` — template danh mục/kênh mặc định của `!setup`
- `data/shop.json` — danh sách vật phẩm trong `!shop`
- `utils/database.py` — chỉnh số tiền daily/work, cooldown, tỉ lệ rob thành công

---

## Cài đặt & chạy bot

### 📱 Termux (Android)

```bash
pkg update && pkg upgrade -y
pkg install python git -y
cd discord-setup-economy-bot
pip install -r requirements.txt
cp .env.example .env
nano .env   # điền token + api key, Ctrl+X, Y, Enter để lưu
python bot.py
```

Chạy nền bằng `tmux`:
```bash
pkg install tmux -y
tmux new -s bot
python bot.py
# Ctrl+B rồi D để thoát mà bot vẫn chạy
```

### 💻 GitHub Codespaces

1. Push project lên 1 repo GitHub
2. **Code → Codespaces → Create codespace on main**
3. Trong terminal:
```bash
pip install -r requirements.txt
cp .env.example .env
```
4. Điền `DISCORD_TOKEN` và `GEMINI_API_KEY` vào `.env`
   (khuyến khích dùng **Codespaces Secrets** thay vì để trong `.env`)
5. Chạy:
```bash
python bot.py
```

⚠️ Codespaces free tier tự tắt sau ~30 phút không hoạt động — không phù hợp chạy 24/7 miễn phí.

### 🪟 Windows CMD

```cmd
cd discord-setup-economy-bot
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
notepad .env
python bot.py
```

(Yêu cầu Python 3.10+, tick **Add Python to PATH** khi cài)

---

## Cấu trúc thư mục

```
discord-setup-economy-bot/
├── bot.py                   # Entry point, load 3 cog
├── config.json               # Template danh mục/kênh mặc định
├── requirements.txt
├── .env.example
├── data/
│   ├── shop.json              # Danh sách vật phẩm cửa hàng
│   └── economy.db             # SQLite DB (tự tạo khi chạy lần đầu)
├── cogs/
│   ├── setup.py               # Lệnh setup/tạo/đổi tên danh mục & kênh
│   ├── rules.py                # Lệnh !rules — Gemini AI tạo nội quy
│   └── economy.py              # Toàn bộ lệnh economy
└── utils/
    ├── gemini_client.py        # Gọi Gemini API
    └── database.py              # Lớp SQLite async cho economy
```

## Changelog

**v2.2 (cập nhật README)**
- 📝 Bổ sung hướng dẫn chỉnh `.env` trực tiếp trên từng môi trường (Termux/Codespaces/Windows CMD) thay vì chỉ nói chung chung

**v2.2**
- 🔄 `!daily` đổi cơ chế: **lần đầu tiên** dùng được đúng **10.000.000 🪙**, từ **lần thứ 2 trở đi** chỉ còn random **10.000–20.000 🪙** mỗi ngày
- ➕ Thêm cột `daily_count` trong DB để theo dõi số lần mỗi user đã nhận daily (tự động migrate DB cũ nếu đã có sẵn `data/economy.db`)

**v2.1**
- ❌ Xóa toàn bộ lệnh admin chỉnh tiền (`addmoney`, `removemoney`, `resetbalance`) — tránh mất cân bằng kinh tế
- 🔄 `!daily` đổi từ số cố định sang thưởng ngẫu nhiên **10.000.000 – 15.000.000 🪙**

**v2.0**
- ➕ Thêm toàn bộ hệ thống Economy: ví/ngân hàng, daily, work, pay, rob, shop, inventory, leaderboard
- ➕ Lệnh admin quản lý tiền: `!addmoney`, `!removemoney`, `!resetbalance`
- ➕ Lưu dữ liệu bằng SQLite (`aiosqlite`), tách theo từng server (guild_id)

**v1.0**
- Setup danh mục/kênh tự động, tùy chỉnh tên
- Tạo Rules bằng Gemini AI theo 3 mức độ (thấp / trung bình / cao)

## Roadmap (v2.1+)
- [ ] Slash command song song với prefix command
- [ ] Mini game (`!fish`, `!blackjack`, `!slot`) tiêu tốn/kiếm thêm tiền
- [ ] Role reward khi mua vật phẩm trong shop
- [ ] Giao diện chọn mức độ rules bằng nút bấm (buttons)
