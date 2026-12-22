# LumiChess MVP — Spec

## Nima qilinadi

Chess.com'da o'ynalgan bitta partiyani chuqur (Stockfish) tahlil qilib, aynan o'sha partiyadan kelib chiqqan maksimal 3 ta aniq, amaliy topshiriq beruvchi bepul va ochiq-manbali veb-xizmat.

## Auditoriya

0–1800 reyting, 12–40 yosh, self-study (yakka tartibda o'rganuvchi) havaskorlar. Jiddiy darslik emas, bachkana o'yin ham emas — "deep analyser", deep study emas.

## Oqim (user flow)

1. Foydalanuvchi chess.com username kiritadi **yoki** partiya linkini/PGN matnini qo'lda joylaydi.
2. Tizim partiyani oladi: username bo'lsa — chess.com Public Data API orqali eng oxirgi tugagan partiyani avtomatik topadi; qo'lda bo'lsa — PGN/link'dan parslaydi.
3. Stockfish bilan move-by-move tahlil qilinadi (aniqlik ball, move label: Brilliancy...Blunder, eval grafigi).
4. Tahlil natijasidan kelib chiqib, qoida-asosli generator 1–3 ta topshiriq yaratadi (shart emas darslik — mashq, ogohlantirish, tushuncha va h.k. bo'lishi mumkin).
5. Natija bitta sahifada ko'rsatiladi: eval grafigi, move list + labellar, topshiriqlar ro'yxati.

## Qoidalar / cheklovlar

- Faqat veb (desktop brauzer). Mobil ilova yo'q, mobil-maxsus UI moslashuvi talab qilinmaydi.
- Faqat rasmiy ruxsat etilgan ma'lumot manbalari: chess.com **Public Data API** (`api.chess.com/pub/...`, kalit kerak emas), hech qanday scraping yo'q.
- Bepul va xarajatsiz boshlang'ich versiya: server-side Stockfish (mavjud infratuzilma, git.univel.uz), tashqi pullik API chaqiruvi yo'q.
- Topshiriqlar soni qat'iy ≤ 3.
- Chiqarilgan matn/UI jiddiy darslik tiliga ham, bachkana o'yin tiliga ham og'ib ketmasligi kerak.

## MVP doirasi (bu reja qamrab oladigan qism)

- Chess.com'dan partiya olish: username → oxirgi partiya (A) va qo'lda PGN/link kiritish (B).
- Stockfish tahlili: har bir yurish uchun eval, best move, move classification (Blunder/Mistake/Inaccuracy/Good/Excellent/Brilliant).
- Qoida-asosli coach: tahlil natijasidan ≤3 topshiriq.
- Bitta HTTP endpoint + minimal frontend sahifa bu oqimni ko'rsatish uchun.

## MVP doirasidan tashqarida (keyingi bosqich, bu rejada YO'Q)

- AI coach'ning LLM qatlami (OmniRoute fallback, BYOK) — qoida-asosli generator ustiga interfeys sifatida keyinroq qo'shiladi, bu rejada faqat shu qatlam uchun joy qoldiriladi (bitta funksiya chaqirig'i orqali almashtiriladigan qilib yoziladi), implementatsiya qilinmaydi.
- Profile Report (1000 partiya statistikasi), Puzzles, Elo Maxing, community — keyingi bosqich.
- Avtomatik "chess.com'dan taklif" (browser extension) — keyingi bosqich; MVP faqat username/PGN kiritish orqali ishlaydi.
