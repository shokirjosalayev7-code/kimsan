# Telegramda Ko'p Fanli Test Boti

Turli fanlardan 10 ta savol bilan test o'tkazuvchi Telegram bot.

## Tavsif

Bot turli fanlardan interaktiv test o'tkazadi. Har test 10 ta savoldan iborat.

## Mavjud Fanlar

- 📐 **Matematika** - Arifmetik amallar, tenglamalar, darajalar
- 🇬🇧 **Ingliz Tili** - Grammatika, so'z bilimi, imlo
- 🇺🇿 **Ona Tili (Uzbek)** - Til qoidalari, grammatika
- 📚 **Adabiyot** - Shoir va yozuvchilar, tarixiy asarlar
- 🧬 **Biologiya** - Hujayra, organizmlar, sog'liq
- ⚗️ **Kimyo** - Elementlar, formulalar, reaksiyalar
- 📜 **O'zbek Tarixi** - Davlatlar, tarixiy shaxslar, voqealar
- 🌍 **Jahon Tarixi** - Jahon voqealari, imperator davlatlar

## Imkoniyatlar

- ✅ 8 ta turli fan
- ✅ Har safar yangi dinamik savollar
- ✅ 4 ta javob varianti bilan Inline klaviatura
- ✅ Har bir javobdan keyin pop-up xabar (to'g'ri/noto'g'ri)
- ✅ Foiz bilan natijalarni hisoblash
- ✅ Natijalarga qarab shaxsiylashtirilgan xabarlar
- ✅ Yordam va bot haqida ma'lumot
- ✅ Barcha so'rovlarni asinxron qayta ishlash

## Texnologiyalar

- Python 3.8+
- aiogram 3.24
- python-dotenv

## O'rnatish

### 1. Fayllarni yuklab oling

### 2. Virtual muhit yarating (tavsiya etiladi)

```bash
python -m venv venv
```

### 3. Virtual muhitni faollashtiring

**Windows:**
```bash
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

### 4. Bog'liqliklarni o'rnating

```bash
pip install -r requirements.txt
```

### 5. `.env` faylini yarating

`.env.example` faylini `.env` ga nusxalang:
```bash
copy .env.example .env
```

### 6. Bot tokenini oling

1. Telegramda [@BotFather](https://t.me/botfather) ni toping
2. `/newbot` buyrug'ini yuboring
3. Bot yaratish bo'yicha ko'rsatmalarga amal qiling
4. Olingan tokenni nusxalang

### 7. Tokenni sozlang

`.env` faylini oching va tokeningizni qo'ying:
```
BOT_TOKEN=sizning_tokeningiz
```

## Ishga tushirish

Botni quyidagi buyruq bilan ishga tushiring:

```bash
python math_bot.py
```

Quyidagi xabarni ko'rishingiz kerak:
```
INFO:__main__:Bot ishga tushmoqda...
```

## 📱 Foydalanish

1. Telegramda botingizni toping
2. `/start` buyrug'ini yuboring
3. Harakatni tanlang:
   - **🎓 Fanni tanlash** - fan tanlash menyu (8 ta fan)
   - **❓ Yordam** - ko'rsatma olish
   - **👤 Muallif haqida** - bot haqida ma'lumot

### Buyruqlar

- `/start` - asosiy menyuni ko'rsatish

## Test qanday ishlaydi

1. "Fanni tanlash" tugmasini bosganingizdan keyin fanlar ro'yxati ko'rsatiladi
2. Fanni tanlaganingizdan keyin bot birinchi savolni yuboradi
3. Har bir savol ostida 4 ta javob varianti bilan tugmalar
4. Javob tanlaganingizdan keyin pop-up xabar paydo bo'ladi:
   - ✅ "To'g'ri!" - agar javob to'g'ri bo'lsa
   - ❌ "Noto'g'ri! To'g'ri javob: X" - agar javob noto'g'ri bo'lsa
5. Keyingi savol avtomatik yuklanadi
6. 10-savoldan keyin natijalar ko'rsatiladi:
   - Fanning nomi
   - To'g'ri javoblar soni
   - To'g'ri javoblar foizi
   - Shaxsiylashtirilgan xabar

## Savollar

**Matematika fanida:**
- **Oson savollar**: 1 dan 100 gacha sonlar bilan qo'shish va ayirish
- **O'rta savollar**: 2 dan 15 gacha sonlar bilan ko'paytirish va bo'lish
- **Qiyin savollar**: 
  - Darajalar (masalan: 2³ + 5²)
  - Tenglamalar (masalan: x + 15 = 42)
  - Murakkab amallar (masalan: (12 + 8) × 3 - 10)

**Boshqa fanlar:**
- Turli qiyinlikdagi 10 ta savoldan iborat
- Fanning o'ziga xos savollari

## Baholash tizimi

- **100%** - 🏆 Matematika dahosi!
- **80-99%** - 🎉 A'lo!
- **60-79%** - 👍 Yaxshi!
- **40-59%** - 📖 Yomon emas!
- **0-39%** - 💪 Mashq sizni kuchli qiladi!

## Loyiha tuzilmasi

```
.
├── math_bot.py          # Asosiy bot fayli
├── config.py            # Konfiguratsiya (token yuklash)
├── requirements.txt     # Bog'liqliklar
├── .env.example        # Muhit o'zgaruvchilari uchun shablon
├── .env               # Sizning muhit o'zgaruvchilaringiz (qo'lda yaratiladi)
└── README.md          # Ushbu fayl
```

## Muammolarni hal qilish

### Bot ishga tushmaydi yoki `TelegramUnauthorizedError` xatosi
- `.env` faylida **haqiqiy** BOT_TOKEN ko'rsatilganligini tekshiring
- Test tokeni (123456:ABC-DEF...) emas, haqiqiy tokenini qo'ying
- Tokenni @BotFather'dan yangi olishni sinab ko'ring

### Bot javob bermaydi
- Bot ishga tushganligiga ishonch hosil qiling
- Internet aloqasini tekshiring
- Xatolar uchun loglarni tekshiring

### Haqiqiy tokenni qanday olish?
1. Telegramda [@BotFather](https://t.me/botfather) ni toping
2. `/newbot` buyrug'ini yuboring
3. Bot yaratish bo'yicha ko'rsatmalarga amal qiling
4. Olingan tokenni `BOT_TOKEN=` dan keyin `.env` fayliga qo'ying
5. Botni qayta ishga tushiring

## Litsenziya

Ushbu loyiha ta'lim maqsadlarida yaratilgan va erkin foydalanish uchun ochiq.