---
title: "XIRR vs CAGR: SIP ka return 6.2% ya 12%? Sahi hisaab"
description: "XIRR vs CAGR ka seedha fark: ₹10,000 SIP 5 saal mein ₹8.11 lakh bani to galat CAGR 6.2% dikhega, asli XIRR 12% hai. Table, misaal aur Excel formula."
date: 2026-11-29
slug: xirr-vs-cagr-kya-fark-hai
tool_name: Free CAGR Calculator
tool_url: https://retirementplankaro.com/cagr-calculator/
updated: 2026-12-27
audited: 2026-12-27
---

**Seedha jawab:** Agar aapne **₹10,000 mahina SIP** 5 saal kiya aur paisa **₹8.11 lakh** ho gaya, to CAGR formula lagaane par return sirf **6.2%** dikhega. Lekin asli return, yaani **XIRR**, **12%** hai. **XIRR vs CAGR** ka yahi fark hai: ek baar ke paise (lumpsum) ke liye CAGR, aur SIP ke liye XIRR.

Bahut log apne mutual fund app mein "XIRR" aur fund ki website par "CAGR" dekh kar confuse ho jaate hain. Kuch log SIP ka return khud CAGR se nikaal lete hain aur sochte hain ki fund ne kuch kamaya hi nahi. Is article mein hum simple numbers se samjhenge ki dono mein kya fark hai aur aapko kaunsa number dekhna chahiye.

Saare numbers Python mein nikaale gaye hain, 12% saalana return maan kar. Market linked return guaranteed nahi hota, ye sirf samajhne ke liye hai.

## CAGR kya hai?

CAGR yaani **Compound Annual Growth Rate**. Ye batata hai ki ek baar lagaaya gaya paisa har saal average kitne % se badha.

Formula simple hai:

CAGR = (Final value / Shuru ka paisa) ^ (1 / saal) − 1

**Misaal:** Aapne ₹1 lakh ek baar lagaaye, aur 5 saal baad wo ₹2 lakh ho gaye. To CAGR = (2 / 1)^(1/5) − 1 = **14.87%** saalana.

CAGR tab sahi hai jab paisa **ek hi baar** daala gaya ho aur beech mein na kuch daala, na nikaala. Fund ki website par "5 saal ka return" jo dikhta hai, wo isi tarah ka lumpsum CAGR hota hai.

## XIRR kya hai?

XIRR yaani **Extended Internal Rate of Return**. Ye tab kaam aata hai jab paisa **alag-alag tareekh** par daala ya nikaala gaya ho, jaise SIP mein har mahine.

SIP mein pehli kisht 5 saal market mein rehti hai, lekin aakhri kisht sirf 1 mahina. CAGR ye fark nahi samajhta. Wo maan leta hai ki poore ₹6 lakh pehle din se 5 saal ke liye lage the. Isliye return bahut kam dikhta hai.

XIRR har kisht ki tareekh aur amount ko alag se ginta hai. Isliye SIP, step-up SIP, beech mein extra paisa, ya SWP sab ka sahi saalana return XIRR hi batata hai. Excel ya Google Sheets mein `=XIRR()` formula se bhi ye nikaal sakte hain.

## XIRR vs CAGR: ₹10,000 SIP ka table

Neeche ₹10,000 mahina SIP ka hisaab hai, maan lijiye fund ne asli mein **12% saalana** kamaya:

| SIP kitne saal | Aapne daala | Final value | Absolute return | Galat CAGR (total par) | Asli XIRR |
|---|---|---|---|---|---|
| 3 saal | ₹3.6 lakh | ₹4.31 lakh | 19.7% | 6.2% | 12% |
| 5 saal | ₹6 lakh | ₹8.11 lakh | 35.2% | 6.2% | 12% |
| 10 saal | ₹12 lakh | ₹22.4 lakh | 86.7% | 6.4% | 12% |

Table dekhiye: fund ne har case mein **12%** kamaya, lekin total paise par CAGR lagaane se sirf **6.2-6.4%** dikhta hai. Yaani lagbhag **aadha**. Is galti ki wajah se kai log achha chal raha SIP bhi band kar dete hain, aur iska nuksan bada hai: [SIP band karne se kitna nuksan](/sip-band-karne-se-kitna-nuksan/).

**Absolute return** (35.2%, 86.7%) bhi saalana return nahi hai. Wo sirf batata hai ki total paise par kitna % fayda hua, chahe kitne bhi saal lage.

Apne lumpsum investment ka CAGR khud nikaalne ke liye [free CAGR Calculator](https://retirementplankaro.com/cagr-calculator/?utm_source=blog&utm_medium=article&utm_campaign=xirr-vs-cagr-kya-fark-hai) use karein. SIP ka future value dekhna ho to [SIP Calculator](https://retirementplankaro.com/sip-calculator/?utm_source=blog&utm_medium=article&utm_campaign=xirr-vs-cagr-kya-fark-hai) dekhein.

## Lumpsum vs SIP: same 12%, alag final value

Ek aur cheez samajhiye. Agar wahi ₹6 lakh aap pehle din **ek saath** 12% par lagaate, to 5 saal baad **₹10.57 lakh** hote. SIP mein same ₹6 lakh ₹8.11 lakh bane.

Iska matlab ye nahi ki SIP ka return kam tha. Dono ka saalana return 12% hi hai. Fark sirf itna hai ki lumpsum mein poora paisa 5 saal laga raha, aur SIP mein paisa dheere-dheere aaya. Isliye final value ko dekh kar return judge na karein, XIRR dekhein. Lumpsum ka lamba hisaab yahan hai: [1 lakh lumpsum 20 saal mein kitna banega](/1-lakh-lumpsum-20-saal-mein-kitna-banega/) aur [10 lakh lumpsum 10 saal mein kitna banega](/10-lakh-lumpsum-10-saal-mein-kitna-banega/).

## Kab kaunsa number dekhein?

- **Lumpsum, ek baar paisa:** CAGR dekhein. XIRR bhi same aayega.
- **SIP, step-up SIP, beech mein top-up:** XIRR dekhein.
- **SWP ya beech mein paisa nikaala:** XIRR dekhein.
- **Do funds ko compare karna ho:** Fund ka 3, 5, 10 saal ka CAGR dekhein, kyunki wo sabke liye same tareeke se nikalta hai.
- **Apna portfolio kaisa chal raha:** App mein apna XIRR dekhein.

Lambi SIP ka plan banana ho to hamara article [₹1 crore ke liye kitni SIP chahiye](https://www.retirementplankaro.com/articles/sip-for-1-crore/) padhein. Badi SIP ka hisaab: [₹25,000 SIP 15 saal mein kitna banega](/25000-sip-15-saal-mein-kitna-banega/). Retirement ke baad paisa nikaalne ka hisaab [SWP se har mahine kitna nikaal sakte hain](https://www.retirementplankaro.com/articles/annuity-vs-swp-retirement-income/) mein hai.

## 3 aam galtiyan

1. **SIP ka return CAGR se nikaalna.** Upar dekha, return aadha dikhega.
2. **1-2 saal ka XIRR dekh kar ghabrana.** Shuru ke saalon mein XIRR bahut upar-neeche hota hai. Equity fund ko kam se kam 5-7 saal dein.
3. **Absolute return ko saalana samajhna.** 10 saal mein 86% ka matlab 8.6% saalana nahi hai. Har cheez ka time dekhein.

## FAQ

### XIRR aur CAGR mein kya fark hai?

CAGR ek baar lagaaye paise ka saalana growth rate hai. XIRR alag-alag tareekh par lagaaye ya nikaale paise ka saalana return hai. Lumpsum mein dono same aate hain, SIP mein sirf XIRR sahi hai.

### SIP ke liye XIRR kyon dekhte hain?

SIP mein har kisht alag samay tak market mein rehti hai. XIRR har kisht ki tareekh ginta hai. CAGR poore paise ko pehle din se gin leta hai, isliye SIP ka return lagbhag aadha dikhata hai.

### Achha XIRR kitna hota hai?

Koi fixed number nahi hai. Apne XIRR ko inflation (November 2026 mein 6.17%) aur FD rate se compare karein. Equity SIP ka 5+ saal ka XIRR agar FD aur inflation se kaafi upar hai, to paisa badh raha hai. Pichhla return future ki guarantee nahi hai.

### Kya XIRR negative ho sakta hai?

Haan. Agar market gira hua hai aur aapka current value daale gaye paise se kam hai, to XIRR negative aayega. Equity mein ye short term mein normal hai.

### XIRR kaise calculate karein?

Excel ya Google Sheets mein ek column mein tareekh aur doosre mein amount likhein. Har SIP kisht minus (−) mein, aur aaj ki value plus mein. Phir `=XIRR(amounts, dates)` lagaayein. Zyaadatar mutual fund apps ye number khud dikhate hain.
