Kategori: Checker / wallet-recap (verktyg för traders)
Tagline: Your year in the trenches.
Plattform: pump.fun
CA: CE58jsZqtMFpyWrKHSgyYsULeSo1U6D5yzKBF19qpump   Domän: (ej vald)   X: https://x.com/TrenchsWrapped
Stil: labkit · feed (checker) · eget tema "paper" (krämvit, svart, ultramarin #2B36F0) · eget typsnitts-set (Unbounded / Hanken Grotesk / Spline Sans Mono)

WRAPPED: klistra in en publik Solana-adress och få ditt 2026 i trencherna som tio story-kort, i 9:16 och 1:1. Sajten ber ALDRIG om privat nyckel, seed phrase eller wallet-anslutning. Klistrar man in något som ser ut som en privat nyckel eller seed phrase raderas det direkt och skickas ingenstans.

## Vad som är riktigt / larp
Riktigt (fungerar live):
- Läser walletens hela 2026 via Helius (getTransactionsForAddress, 1 000 per anrop; faller tillbaka på Enhanced Transactions om planen saknar den). Upp till ca 30 000 transaktioner per wallet, sedan märks det "cut off".
- Utan Helius-nyckel: quick mode, de senaste 1 000 transaktionerna via en publik Solana-RPC (publicnode), märkt på sajten.
- Realiserad PnL räknad på SOL in och SOL ut i varje swap (genomsnittskostnad, bara den sålda delen). Inga historiska priser behövs. Dollar via SOL-priset (CoinGecko, reserv DexScreener).
- Avgifter: plattform (avgiftsöverföringar i trades, sälj uppskattade från köpens avgiftsnivå), terminaler och bottar (samma 29 appar som KEYRING, apps.json), priority- och nätverksavgifter (inkl. misslyckade transaktioner), tips (Jito + Helius Sender).
- Bästa/sämsta trade, längsta hold, rugs (coins som gett tillbaka 10 % eller mindre), timmen du tradar mest, trader-typ (Sniper < 5 min, Flipper < 1 dag, Holder).
- Största round trip: prishistorik från GeckoTerminal för de 5 största positionerna.
- Korten: story-spelare, helskärm, nedladdning som PNG 1080×1920 och 1080×1080, Share-knapp på mobil, delbar länk ?w=ADRESS.
Larp (märkt "just for fun" på kortet): "Top X% of trenchers".

## Fyll i vid launch   (CONFIG överst i index.html: ca, x, buy, domain)
- ca och x är ifyllda. domain: visas på korten och i delningstexten när den är vald. buy: lämnas tom (köpknappen går till pump.fun).
- HELIUS_API_KEY: gratis Helius-nyckel (dashboard.helius.dev) som Environment Variable i Vercel-projektet, sedan redeploy. Utan den kör sajten quick mode.

## Kolla efter deploy  (lampan, coins laddar, typsnitt, og-bild på X)
- Lampan under adressrutan ska säga "Live · full year".
- Klistra in en riktig wallet: korten ska fyllas med riktiga siffror och "Your 2026, itemized" dyka upp.
- Download ska ge en PNG med rätt typsnitt.
- og-bilden visas när länken klistras in på X.

## Filer
- index.html, docs.html: sajten (byggd med labkit, eget tema)
- api/history.js: läser walletens 2026 från Helius (nyckeln ligger bara i Vercel)
- api/proxy.js: prisdata när webbläsaren inte når källan direkt
- apps.json: terminaler och bottars avgifts-wallets
- vendor/html-to-image.js: gör om korten till PNG
- grafik/: pfp, banner, launch-bild, og, fav + render.py
