---
title: "Option chain kaise padhe 2027: CE, PE, OI ka matlab (beginners)"
description: "Option chain kaise padhe: beech mein strike price, left mein CE (call), right mein PE (put), aur OI yaani khule contracts. Aasan udaharan ke saath."
date: 2026-12-31
updated: 2027-01-01
audited: 2027-01-01
slug: option-chain-kaise-padhe
tool_name: Futures & Options Masterclass
tool_url: https://www.retirementplankaro.com/courses/futures-options/
linkedin: skip
---

Option chain kaise padhe, iska seedha jawab: table ke beech wale column mein strike price hota hai, uske left side Call options (CE) ka data aur right side Put options (PE) ka data. Har row ek strike ki kahani batati hai: premium (LTP), OI yaani kitne contracts abhi khule hain, OI mein badlav, volume aur IV. Bas itna samajh gaye to aadhi option chain padh li.

> **Zaroori soochna:** Yeh lekh sirf shiksha (education) aur jaankari ke liye hai. Retirement Plan Karo aur iske lekhak SEBI-registered Investment Adviser ya Research Analyst nahi hain. Isme kisi share, fund ya security ko kharidne, bechne ya rakhne ki salah nahi di gayi hai. Share market mein nivesh market risk ke adheen hai. Koi bhi nivesh karne se pehle SEBI-registered Investment Adviser se salah lein.

Is lekh ke saare numbers ek kaalpanik "MX50 index" ke hain (level 10,000, lot size 75). Ye asli bhav nahi hain.

## Option chain kya hai aur kahan dikhti hai

Option chain ek list hai jismein kisi index ya share ke saare option contracts ek hi expiry ke liye, strike ke hisaab se line mein lage hote hain. NSE ki website par "Option Chain" page hai, aur har broker ke app mein bhi yahi data hota hai.

Sabse upar underlying (index ya share) aur expiry date chunni hoti hai. Expiry badli to poora table badal jaata hai, isliye pehle expiry dekh lein.

## CE aur PE ka matlab

- **CE (Call European):** call option. Ye haq deta hai ki expiry par underlying ko strike price par lene ka. Underlying upar jaaye to call ka premium aam taur par badhta hai.
- **PE (Put European):** put option. Ye haq deta hai ki expiry par underlying ko strike price par dene ka. Underlying neeche jaaye to put ka premium aam taur par badhta hai.

"European" ka matlab hai ki contract sirf expiry par settle hota hai. India mein index options cash settled hote hain, yaani asli shares ka len-den nahi, sirf fark ka paisa.

Har option mein do log hote hain. **Option holder** premium deta hai aur uska nuksaan premium tak seemit rehta hai. **Option writer** premium leta hai, lekin uska nuksaan bahut bada ho sakta hai.

## Option chain kaise padhe: ek udaharan table

Maan lijiye MX50 index 10,000 par hai. Option chain ka ek chhota hissa aisa dikhega:

| CE OI | CE LTP (₹) | Strike | PE LTP (₹) | PE OI |
|---|---|---|---|---|
| 42,000 | 148 | 9,900 | 30 | 1,18,000 |
| 61,000 | 112 | 9,950 | 44 | 96,000 |
| 1,04,000 | 78 | **10,000 (ATM)** | 66 | 1,12,000 |
| 1,21,000 | 52 | 10,050 | 96 | 57,000 |
| 1,39,000 | 33 | 10,100 | 131 | 31,000 |

Isko row by row padhein:

1. **Beech ka column (Strike):** 10,000 index level ke sabse paas hai, isliye ise ATM (At The Money) kehte hain.
2. **ITM aur OTM:** 9,900 aur 9,950 ki calls ITM (In The Money) hain, kyunki index strike se upar hai. 10,050 aur 10,100 ki calls OTM (Out of The Money) hain. Puts mein ulta: 10,050 aur 10,100 ke puts ITM hain.
3. **LTP (Last Traded Price):** ek unit ka premium. 10,050 CE ka LTP ₹52 hai, to ek lot ka premium 52 x 75 = ₹3,900 hua.
4. **OI (Open Interest):** kitne contracts abhi khule hain (band nahi hue). 10,100 CE par 1,39,000 OI ka matlab hai wahan bahut log positions rakhe hue hain, bas itna. Isse ye pata nahi chalta ki kaun sahi hai.

## Premium ke do hisse: intrinsic value aur time value

Har premium do hisson se banta hai. Intrinsic value = option ki abhi ki "asli" keemat; baaki sab time value hai, jo expiry ki taraf jaate-jaate ghat kar zero ho jaati hai.

- 9,900 CE: premium ₹148 = intrinsic ₹100 (10,000 - 9,900) + time value ₹48
- 10,000 CE (ATM): premium ₹78, poora time value
- 10,100 PE: premium ₹131 = intrinsic ₹100 + time value ₹31

Beginners ki sabse aam galti yahi hai: sasta OTM option dekh kar sochna ki "sirf ₹33 hai". Wo ₹33 poora time value hai, aur expiry tak index wahan na pahuncha to wo poora khatam ho jaata hai.

## Breakeven ka hisaab: holder aur writer

**Call holder (10,050 CE, premium ₹52, lot 75):**

- Kul premium diya: ₹3,900
- Breakeven = 10,050 + 52 = 10,102
- Expiry par index 9,950 ya 10,050 raha: poora ₹3,900 gaya
- Expiry par 10,102: na nafa na nuksaan
- Expiry par 10,200: (150 - 52) x 75 = ₹7,350 nafa

Yaani index ko expiry tak 102 point se zyada upar jaana tha.

**Put holder (9,950 PE, premium ₹44):** kul premium ₹3,300, breakeven 9,950 - 44 = 9,906. Expiry par index 10,000 raha to ₹3,300 gaya; 9,800 par gaya to (150 - 44) x 75 = ₹7,950 nafa.

**Call writer (10,050 CE):** writer ko ₹3,900 milte hain. Lekin expiry par index 10,250 chala gaya to fark 200 point ka hua: (52 - 200) x 75 = ₹11,100 ka nuksaan. Isliye writer ko broker ke paas kaafi margin rakhna padta hai, aur uska risk premium se kahin bada hota hai.

## OI change aur PCR: kya batate hain, kya nahi

**Change in OI:** kisi strike par OI 1,20,000 se 1,50,000 hua, to 30,000 naye contracts khule. OI ghate to positions band ho rahi hain. Ye disha nahi batata.

**PCR (Put Call Ratio):** kul PE OI / kul CE OI. Hamari table mein 4,14,000 / 4,67,000 = 0.89. Kai log PCR ko "mood meter" maante hain, lekin ek hi number se andaza lagana kaafi galat ho sakta hai, kyunki har contract ke peeche holder aur writer dono hote hain.

**IV (Implied Volatility):** option ke premium se nikala gaya andaza ki market aage kitna utaar-chadhaav soch raha hai. IV zyada = premium mehenga. Results, budget ya kisi badi ghatna se pehle IV aksar badh jaata hai aur baad mein gir jaata hai.

**Bid / Ask:** Bid woh keemat hai jis par koi lene ko taiyaar hai, Ask jis par koi dene ko. Dono mein bada fark (spread) ho to us strike mein liquidity kam hai, aur order lagate hi nuksaan shuru ho sakta hai.

## Risk aur aam galtiyan

1. **Sirf OI dekh kar disha maan lena.** Sabse zyada OI wali strike koi deewar nahi hai; OI har minute badalta hai.
2. **Expiry na dekhna.** Galat expiry ki chain padh li to poora hisaab galat.
3. **Lot size bhool jaana.** ₹52 premium dikhta hai, lekin asli kharcha ₹3,900 hai (75 units).
4. **Time decay ko nazar-andaaz karna.** Expiry paas aate hi OTM options ka premium tezi se ghatta hai.
5. **Writing ko "aasan income" samajhna.** Writer ka nuksaan premium se kai guna ho sakta hai, jaisa ₹11,100 wale udaharan mein dikha.
6. **Charges bhoolna.** Brokerage, STT, exchange charges aur GST har trade par lagte hain.

SEBI study: FY25 mein F&O ke 91% individual traders ko nuksaan hua. Usi study ke mutabik FY25 mein individual traders ka kul shuddh nuksaan ₹1,05,603 crore tha, yaani average lagbhag ₹1.1 lakh prati trader. Option chain padhna seekhna samajh ke liye zaroori hai, lekin ye kisi tarah ka nafa pakad lene ka formula nahi hai.

## Facts khud kaise check karein

- **Option chain ka structure:** nseindia.com par "Option Chain" page kholein, underlying aur expiry chunein, aur columns (OI, Chng in OI, Volume, IV, LTP, Bid, Ask, Strike) khud dekhein.
- **Lot size aur expiry:** ye samay-samay par badalte hain. NSE ke circulars mein contract specifications dekhein, kisi purane blog ya video par bharosa na karein.
- **Shiksha ke niyam:** SEBI ke 8 May 2026 ke circular ke hisaab se, 1 July 2026 se, shiksha ke liye market price data kam se kam 30 din purana hi istemaal ho sakta hai.

Derivatives ki certification exam ke baare mein jaanna ho to hamara lekh [NISM Series VIII equity derivatives exam](/nism-series-viii-equity-derivatives-exam/) padhein. Expiry wale hafton mein chhuttiyan kab hain, ye [stock market holidays 2027](/stock-market-holidays-2027/) mein dekhein. Market kis samay khulta hai aur F&O segment kab band hota hai, ye [share market timing 2027](/share-market-timing/) mein hai.

Options, Greeks aur risk ko shuru se aaram se seekhna ho to hamara [Futures & Options Masterclass](https://www.retirementplankaro.com/courses/futures-options/?utm_source=blog&utm_medium=article&utm_campaign=option-chain-kaise-padhe) dekh sakte hain. Course sirf shiksha ke liye hai, nivesh salah nahi.

## FAQ

### Option chain mein CE aur PE ka matlab kya hai?

CE ka matlab call option aur PE ka matlab put option hai. Option chain mein CE ka data strike ke left side aur PE ka data right side hota hai.

### Option chain mein OI kya hota hai?

OI (Open Interest) batata hai ki us strike par kitne contracts abhi khule hain, yaani band nahi hue. OI badhna naye contracts khulne ka sanket hai, ghatna positions band hone ka.

### ATM, ITM aur OTM kaise pehchanein?

Underlying ke level ke sabse paas wali strike ATM hai. Call mein level se neeche ki strikes ITM aur upar ki OTM hoti hain; put mein iska ulta. NSE ki site par ITM khane shaded dikhte hain.

### PCR kya hota hai aur kaise nikalte hain?

PCR = kul put OI / kul call OI. Udaharan mein 4,14,000 / 4,67,000 = 0.89. Ye sirf ek ratio hai, akele iske bharose disha ka andaza lagana risky hai.

### Kya option chain dekh kar nafa tay ho sakta hai?

Nahi. Option chain sirf jaankari deti hai. SEBI ki study ke mutabik FY25 mein F&O ke 91% individual traders ko nuksaan hua.

## Data sources

- [SEBI circular: shiksha ke liye price data ke niyam](https://www.sebi.gov.in/sebi_data/attachdocs/may-2026/1778242522289.pdf) - 8 May 2026, 1 July 2026 se laagu (30 din ka antar)
- [SEBI study: equity F&O mein individual traders ka nafa-nuksaan](https://www.sebi.gov.in/sebi_data/attachdocs/jul-2025/1751900271726.pdf) - FY 2024-25 ka data, July 2025 mein jaari
- [NSE Option Chain page](https://www.nseindia.com/option-chain) - structure 31 December 2026 ko dekha
- [NSE learn: Greeks mastery program](https://www.nseindia.com/static/learn/greeks-mastery-program) - 31 December 2026 ko dekha
- [Business Standard: SEBI study, FY25 mein 91% traders ko nuksaan](https://www.business-standard.com/markets/news/net-losses-of-traders-in-fo-widens-in-fy25-sebi-study-125070701221_1.html) - 7 July 2025

> **Zaroori soochna:** Yeh lekh sirf shiksha (education) aur jaankari ke liye hai. Retirement Plan Karo aur iske lekhak SEBI-registered Investment Adviser ya Research Analyst nahi hain. Isme kisi share, fund ya security ko kharidne, bechne ya rakhne ki salah nahi di gayi hai. Share market mein nivesh market risk ke adheen hai. Koi bhi nivesh karne se pehle SEBI-registered Investment Adviser se salah lein.
