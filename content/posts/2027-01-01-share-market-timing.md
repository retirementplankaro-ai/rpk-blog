---
title: "Share market timing 2027: 9:15 se 3:30 PM, F&O 3:45 tak"
description: "Share market timing: pre-open 9:00-9:15, normal market 9:15-3:30, closing auction 3:30-3:40, post-close 3:50-4:00 PM. F&O 3:45 tak. Poora schedule."
date: 2027-01-01
slug: share-market-timing
tool_name: Stock Market Masterclass
tool_url: https://www.retirementplankaro.com/courses/stock-market/
linkedin: skip
updated: 2027-01-02
audited: 2027-01-02
---

Share market timing ka seedha jawab: NSE aur BSE ka equity (cash) market Monday se Friday subah **9:15 se dopahar 3:30 baje** tak normal trading ke liye khula rehta hai. Usse pehle **9:00 se 9:15** pre-open session hota hai, aur 7 December 2026 se F&O wale shares ke liye **3:30 se 3:40** tak Closing Auction Session (CAS), phir **3:50 se 4:00** post-close session. Equity F&O (derivatives) ki trading ab **3:45 PM** tak chalti hai.

> **Zaroori soochna:** Yeh lekh sirf shiksha (education) aur jaankari ke liye hai. Retirement Plan Karo aur iske lekhak SEBI-registered Investment Adviser ya Research Analyst nahi hain. Isme kisi share, fund ya security ko kharidne, bechne ya rakhne ki salah nahi di gayi hai. Share market mein nivesh market risk ke adheen hai. Koi bhi nivesh karne se pehle SEBI-registered Investment Adviser se salah lein.

Is lekh ke saare rupee udaharan ek kaalpanik "Company A" ke hain. Ye asli bhav nahi hain.

## Share market timing ek nazar mein (NSE aur BSE, cash market)

Ye schedule SEBI ke 15 October 2026 ke circular aur NSE ke FAQ (6 November 2026 ko update) par aadharit hai, jo 7 December 2026 se laagu hai:

| Samay (IST) | Session | Kya hota hai |
|---|---|---|
| 8:45 - 9:00 AM | Block deal (subah ki window) | Sirf bade saude, kam se kam ₹25 crore ka order |
| 9:00 - 9:08 AM | Pre-open: order entry | Order daalna, badalna, cancel karna (7ve-8ve minute ke beech random band) |
| 9:08 - 9:12 AM | Pre-open: order matching | Opening price tay hota hai, saude match hote hain |
| 9:12 - 9:15 AM | Buffer | Pre-open se normal market mein badlaav |
| 9:15 AM - 3:30 PM | Normal (continuous) market | Poore din ki aam trading |
| 2:05 - 2:20 PM | Block deal (dopahar ki window) | Sirf T+1 wale bade saude |
| 3:30 - 3:40 PM | Closing Auction Session (CAS) | F&O wale shares ka closing price auction se |
| 3:40 - 3:50 PM | Matching aur transition | Auction ke saude match, phir post-close ki taiyaari |
| 3:50 - 4:00 PM | Post-close session | Sirf closing price par order |

Saturday, Sunday aur exchange ki chhuttiyon par market band rehta hai. Saal bhar ki list ke liye hamara lekh [stock market holidays 2027](/stock-market-holidays-2027/) dekhein.

## Pre-open session: 9:00 se 9:15 tak kya hota hai

Raat bhar mein duniya mein bahut kuch hota hai: results, khabrein, videshi bazaar. Agar 9:15 par seedha trading khul jaaye to pehle minute mein bhav bahut uchhal sakta hai. Isliye 15 minute ka pre-open hota hai, jismein ek "call auction" se opening price nikaala jaata hai.

**Kaise kaam karta hai:** 9:00 se lagbhag 9:08 tak log order daalte hain, lekin koi saudaa turant nahi hota. Phir exchange wo price dhoondhta hai jis par sabse zyada shares ka len-den ho sake. Wahi **equilibrium price** us din ka opening price banta hai.

**Ek kaalpanik udaharan (Company A):**

- Lene wale orders: 100 shares ₹505 tak, 200 shares ₹502 tak, 300 shares ₹500 tak, 150 shares ₹498 tak
- Dene wale orders: 250 shares ₹497 se, 200 shares ₹500 se, 150 shares ₹503 se, 300 shares ₹506 se

Har price par hisaab (Python se nikala gaya):

- ₹498 par: lene wale 750, dene wale 250, match sirf 250
- **₹500 par: lene wale 600, dene wale 450, match 450 (sabse zyada)**
- ₹502 par: lene wale 300, dene wale 450, match 300

To opening price ₹500 tay hoga aur 450 shares ka len-den hoga, yaani ₹2,25,000 ka saudaa. Jo 150 shares ke order ₹500 par bache, wo 9:15 ke baad normal market mein chale jaate hain.

Dec 2025 se NSE ne F&O mein bhi pre-open shuru kiya hai, lekin sirf futures (chaalu mahine ke, aur expiry se pehle ke aakhri 5 din mein agle mahine ke bhi) ke liye. Options ke liye pre-open nahi hai.

## Normal market: 9:15 AM se 3:30 PM

Ye "continuous trading session" hai. Yahan har order aate hi match hota hai, agar saamne wala order mil jaaye. Do aam order types:

- **Limit order:** aap price tay karte hain. Us price ya behtar par hi saudaa hoga.
- **Market order:** jo bhi us waqt ka bhav mile, us par saudaa. Tez hai, lekin kam liquidity wale share mein bhav aapki soch se door ja sakta hai.

Is session ke dauraan bhav mein achanak bahut badi chaal par price band aur circuit ke niyam bhi lagte hain, jo exchange tay karta hai.

## Closing Auction Session (CAS): 3:30 se 3:40 PM

Ye sabse naya badlaav hai. Pehle har share ka closing price aakhri 30 minute ke VWAP (volume weighted average price) se nikalta tha. SEBI ne 3 August 2026 se CAS shuru kiya aur 15 October 2026 ke circular se isme badlaav kiye, jo 7 December 2026 se laagu hain.

**Kin shares par:** jin shares ke derivatives (F&O) contract kisi bhi exchange par hain. Baaki shares ka closing price abhi bhi purane VWAP tarike se nikalta hai.

**CAS ke 10 minute:**

1. **3:30 - 3:31:** reference price nikalta hai (aakhri 15 minute ka VWAP)
2. **3:31 - 3:36:** limit aur market, dono order daal sakte hain
3. **3:36 - 3:40:** sirf limit order; market order ko badal ya cancel nahi kar sakte. Order entry 3:38 se 3:40 ke beech kisi bhi random pal band ho jaati hai
4. **3:40 - 3:45:** order matching, aur isi se us din ka closing price tay hota hai

Random band hone ka maqsad: koi aakhri second mein bada order daal kar closing price ko apni taraf na kheench sake.

## Post-close session: 3:50 se 4:00 PM

Is 10 minute mein sirf us din ke closing price par order lagte hain. Maan lijiye Company A ka closing price ₹500 tay hua aur kisi ko 50 shares ka order daalna hai, to saudaa sirf ₹500 par hoga (kul ₹25,000), agar saamne wala mil jaaye. Bhav ke upar-neeche ka sawaal nahi.

## F&O ki timing alag kyun hai

7 December 2026 se equity derivatives ka schedule:

- **Stock futures aur options:** 9:15 AM se 3:45 PM, expiry ke din bhi
- **Index futures aur options:** aam dinon mein 3:45 PM tak, lekin expiry ke din expiring index contracts 3:30 PM par band
- Expiring contracts ka settlement price aakhri 30 minute (lagbhag 3:00 se 3:30) ke VWAP se, CAS ke price se nahi

SEBI study: FY25 mein F&O ke 91% individual traders ko nuksaan hua. Timing samajhna sirf niyam jaanne ke liye hai; isse nafa tay nahi hota. Option chain ke columns samajhne ho to hamara lekh [option chain kaise padhe](/option-chain-kaise-padhe/) padhein.

## After Market Order (AMO) aur Muhurat trading

**AMO:** kai broker market band hone ke baad bhi order lene dete hain. Ye order aapke broker ke paas rukta hai aur agle din pre-open ya 9:15 par exchange ko jaata hai. Matlab raat 10 baje daala AMO raat ko execute nahi hota.

**Muhurat trading:** Diwali (Laxmi Pujan) ke din exchange shaam ko ek chhota special session rakhte hain. Iski timing har saal NSE/BSE circular se aati hai. Special sessions mein bhi CAS 10 minute ka hi rehta hai.

## Risk aur aam galtiyan

1. **9:15 ke pehle minute mein market order.** Opening ke waqt bhav tezi se badalte hain; market order ka bhav soch se alag aa sakta hai.
2. **Purani timing yaad rakhna.** 7 Dec 2026 se closing ka tarika badla hai. "Market 3:30 par poora band" ab F&O wale shares ke liye sahi nahi, aur F&O 3:45 tak chalta hai.
3. **AMO ko turant saudaa samajhna.** AMO agle din ke bhav par hi chalega.
4. **Expiry ka din bhoolna.** Expiring index contracts 3:30 par band hote hain, stock F&O 3:45 tak.
5. **Chhutti ka din na dekhna.** Kai log chhutti wale din paise ya shares aane ka intezaar karte hain; settlement bhi trading days se chalta hai.

Intraday (usi din kharid-bech) mein timing ki galti sabse mehngi padti hai. Iska risk aur SEBI ka data [intraday trading kya hai](/intraday-trading-kya-hai-risk/) mein samjhaya gaya hai.
6. **CAS mein market order daal kar bhool jaana.** 3:36 ke baad market order ko na badal sakte, na cancel.

## Facts khud kaise check karein

- **SEBI:** sebi.gov.in par "Legal > Circulars" mein 15 October 2026 ka CAS circular padhein.
- **NSE:** nseindia.com par market timings aur "FAQs for CM and FO for CAS 2.0" dekhein. NSE ki asli site sirf nseindia.com hai; kisi milte-julte naam wali site par bharosa na karein.
- **BSE:** bseindia.com par "Trading session" page dekhein.
- **Chhuttiyan aur special session:** har saal exchange ke circular mein aate hain.

Share market ke basic, order types aur risk ko shuru se aaram se seekhna ho to hamara [Stock Market Masterclass](https://www.retirementplankaro.com/courses/stock-market/?utm_source=blog&utm_medium=article&utm_campaign=share-market-timing) dekh sakte hain. Course sirf shiksha ke liye hai, nivesh salah nahi.

## FAQ

### Share market kitne baje khulta hai aur kitne baje band hota hai?

Normal trading 9:15 AM se 3:30 PM tak hoti hai. Pre-open 9:00 se 9:15 tak hota hai. F&O wale shares ke liye 3:30 se 3:40 Closing Auction Session aur 3:50 se 4:00 post-close session hota hai.

### Pre-open session mein order kab tak daal sakte hain?

9:00 AM se lagbhag 9:08 AM tak. Order entry 7ve aur 8ve minute ke beech kisi random pal band hoti hai, phir 9:12 tak matching aur 9:15 tak buffer.

### Closing Auction Session (CAS) kya hai?

3:30 se 3:40 PM ka 10 minute ka auction, jisse F&O wale shares ka closing price tay hota hai. SEBI ne ise 3 August 2026 se shuru kiya aur 7 December 2026 se iske niyam badle.

### F&O market kitne baje tak chalta hai?

7 December 2026 se stock aur index derivatives 3:45 PM tak chalte hain. Expiry ke din expiring index contracts 3:30 PM par band hote hain.

### Kya Saturday ko share market khulta hai?

Aam taur par nahi. Saturday, Sunday aur exchange holidays par market band rehta hai. Kabhi-kabhi exchange special session (jaise Muhurat trading ya Budget day) ka alag circular nikalte hain.

## Data sources

- [SEBI circular: Closing Auction Session, market timings aur derivatives settlement ki samiksha](https://www.sebi.gov.in/legal/circulars/oct-2026/review-of-certain-aspects-of-the-closing-auction-session-market-timings-and-settlement-methodology-for-derivatives-contracts_105293.html) - 15 October 2026, 7 December 2026 se laagu
- [NSE FAQs for CM and FO for CAS 2.0](https://nsearchives.nseindia.com/web/mediaattachment/2026-11/FAQs_for_CM_and_FO_FOR_CAS_2.0_20261109152618.pdf) - 6 November 2026 ko update
- [NSE FAQs: F&O pre-open session](https://nsearchives.nseindia.com//web/mediaattachment/2025-12/FAQs_for_PreOpen_Session_in_Equity_Derivatives_FO_Segment_20251202123640.pdf) - November 2025 (version 1.0)
- [NSE FAQs: block deal session](https://nsearchives.nseindia.com//web/mediaattachment/2025-12/FAQs_on_Block_Deal_Session_20251205105730.pdf) - 5 December 2025 ko update
- [BSE equity trading session timings](https://bseindia.com/markets/equity/session_timings.aspx) - 1 January 2027 ko dekha
- [SEBI circular: shiksha ke liye price data ke niyam](https://www.sebi.gov.in/sebi_data/attachdocs/may-2026/1778242522289.pdf) - 8 May 2026, 1 July 2026 se laagu (30 din ka antar)
- [Moneylife: SEBI ka 10 minute ka Closing Auction Session](https://www.moneylife.in/article/sebi-introduces-10minute-closing-auction-session-revises-expiry-settlement-rules-for-stock-index-derivatives/81965.html) - 16 October 2026

> **Zaroori soochna:** Yeh lekh sirf shiksha (education) aur jaankari ke liye hai. Retirement Plan Karo aur iske lekhak SEBI-registered Investment Adviser ya Research Analyst nahi hain. Isme kisi share, fund ya security ko kharidne, bechne ya rakhne ki salah nahi di gayi hai. Share market mein nivesh market risk ke adheen hai. Koi bhi nivesh karne se pehle SEBI-registered Investment Adviser se salah lein.
