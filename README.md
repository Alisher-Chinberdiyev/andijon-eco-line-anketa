# ANDIJON ECO LINE — Onlayn nomzod anketasi (MVP)

Ushbu boshlang'ich loyiha bitta tizimda quyidagilarni taqdim etadi:
- nomzodlar uchun web-anketa;
- Telegram bot orqali web-anketaga o'tish va yangi anketa haqida xabar;
- administrator uchun web-panel;
- Telegram administratoriga yangi anketa xabari;
- anketa raqami va yuborilgan vaqt bo'yicha navbat;
- CSV eksport.

## Muhim
Bu MVP ishga tushirish uchun boshlang'ich koddir. Haqiqiy nomzod ma'lumotlarini yig'ishdan oldin:
1. HTTPS domen va xavfsiz hosting sozlang.
2. `ADMIN_PASSWORD` ni kuchli maxfiy parolga almashtiring.
3. `SECRET_KEY` ni tasodifiy uzun qiymatga almashtiring.
4. Ma'lumotlarni saqlash muddati, kimlar ko'rishi va o'chirish tartibini belgilang.
5. Anketadagi sog'liq va sudlanganlikka oid savollar kabi sezgir ma'lumotlarni yig'ish zarurati va qonuniy asosini tashkilot yuristi bilan tekshiring. Keraksiz sezgir ma'lumotlarni yig'mang.
6. Rozilik matnini tashkilot rekvizitlari bilan yuridik tekshiruvdan o'tkazing.

## O'rnatish (Windows)
Python 3.11+ o'rnating, loyiha papkasida terminal oching:

```bash
py -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
copy .env.example .env
```

`.env` faylini to'ldiring:
- `ADMIN_USERNAME` — administrator login
- `ADMIN_PASSWORD` — kuchli parol
- `SECRET_KEY` — uzun tasodifiy kalit
- `PUBLIC_BASE_URL` — sayt manzili, masalan `https://anketa.example.uz`
- `TELEGRAM_BOT_TOKEN` — BotFather bergan token
- `ADMIN_CHAT_ID` — administrator Telegram chat ID

Serverni ishga tushirish:
```bash
uvicorn app:app --host 0.0.0.0 --port 8000
```

Telegram bot alohida terminalda:
```bash
python bot.py
```

Sayt:
- Nomzodlar: `http://127.0.0.1:8000`
- Admin: `http://127.0.0.1:8000/admin`

## Telegram bot
Bot `/start` buyrug'ida nomzodga web-anketa havolasini yuboradi. Bu usul telefon va kompyuterda bir xil anketani ishlatadi. Keyingi bosqichda bot ichida savol-javob shaklida to'liq to'ldirish ham qo'shilishi mumkin.

## Ishlab chiqarish muhiti
SQLite faqat sinov/MVP uchun. Bir nechta administrator va ko'p foydalanuvchi bilan real ishga tushirishda PostgreSQL, zaxira nusxa, HTTPS, audit jurnali va rollarga asoslangan ruxsatlarni sozlang.
