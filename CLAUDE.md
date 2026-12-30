# Retirement Plan Karo Blog

Static blog served at https://www.retirementplankaro.com/blog/ (old blog.retirementplankaro.com redirects there) (Cloudflare Pages project, deploys `public/` from `main` automatically on every push, no build command).

## Adding an article
1. Create `content/posts/YYYY-MM-DD-<slug>.md` with front matter:
   ```
   ---
   title: ...
   description: ... (under 160 characters)
   date: YYYY-MM-DD
   slug: lowercase-words-with-dashes
   tool_name: Free SIP Calculator
   tool_url: https://retirementplankaro.com/sip-calculator/
   ---
   ```
   `pip install --break-system-packages markdown pillow`: build.py also makes public/<slug>/cover.jpg (used on LinkedIn and as og:image).
2. Body in Markdown. Use `## ` sections, one table, a `## FAQ` section where every question is a `### ...?` heading (this becomes FAQ schema).
3. `pip install --break-system-packages markdown` if needed, then `python3 build.py`.
4. Commit both `content/` and `public/` and push to `main`.

## Calculator links (use the most relevant one as tool_url; build.py adds UTM tags automatically)
Base: https://retirementplankaro.com
- /retirement-planner/ (default for retirement corpus, pension, FIRE)
- /sip-calculator/  /lumpsum-calculator/  /swp-calculator/  /cagr-calculator/  /investment-returns-calculator/
- /income-tax-calculator/  /hra-calculator/  /gratuity-calculator/
- /epf-calculator/  /ppf-calculator/  /nps-calculator/  /fd-calculator/  /rd-calculator/  /sukanya-samriddhi-calculator/
- /loan-emi-calculator/  /home-loan-eligibility-calculator/
- /term-insurance-calculator/  /inflation-calculator/  /expense-calculator/
- /life-goal-planner/  /asset-allocation-planner/  /risk-profile-test/  /net-worth-tracker/
- /mutual-fund-portfolio-analysis/  /stock-portfolio-analysis/  /interest-rates-today/
Inside the article body, also link 1-2 relevant calculators naturally, each with
?utm_source=blog&utm_medium=article&utm_campaign=<slug>.

## SEO rules (traffic first)
- Topic: take the FIRST entry in `data/seo_plan.json` whose slug is not already in `content/posts/` or `data/redirects.json` and that has no `covered_by` field (see "No repeat topics"). Use its slug, tool and tool_name. Only if every entry is used, pick a new long-tail question people search (e.g. "₹X SIP Y saal mein kitna banega", "X lakh salary par kitna tax") and append it to the plan.
- Put the exact `keyword` near the start of the title, in the description, in the first 100 words and in one `## ` heading. Title under 65 characters if possible.
- Answer the search question in the first 2-3 lines (the direct number), then explain. Searchers want the answer fast.
- Use the plan's `faq` questions as `### ...?` headings in `## FAQ` (add 1-2 more).
- Link 1-2 older related posts inside the body (`/slug/`), plus the calculator. build.py also adds a "Ye bhi padhein" block automatically.

## Instagram is MANUAL (owner's choice, 4 Dec 2026)
- Never post to Instagram automatically: not through the GitHub Action (data/social_config.json has "instagram": false), not through Windsor, vidIQ or any other tool. Facebook, Threads, Telegram, LinkedIn and the blog continue as before.
- Still make the carousel images, short.mp4, cover.jpg, ig_caption and reel_caption, and send them to the owner (SendUserFile + the caption text) so he can post them himself.

## Quora (owner's choice, 14 Dec 2026): 5 answers a day, posted BY HAND
- A separate daily task prepares 5 answers in English for REAL Quora questions (URLs only from search results, never invented) and sends them to the owner; he or his team posts them. Never post to Quora with any tool or browser: Quora treats automated or bulk promotional posting as spam.
- Link in at most 2 of the 5 answers, only when a blog post or calculator truly answers the question, with "Disclosure: I am the founder of RetirementPlanKaro.com." and ?utm_source=quora&utm_medium=answer. The other answers: pure help, no link, no brand.
- 250-400 words, direct number first, worked example computed in Python, current rules only, educational (no fund names, no guaranteed returns), no emoji. Every answer different in structure.
- Files: data/quora/<date>.md (the day's answers) and data/quora/used.json (question URLs already answered; never answer the same question twice).

## Carousel images (always use the template)
- Write `public/social/<folder>/slides.json` and run `python3 scripts/slides.py public/social/<folder>/slides.json public/social/<folder>` (makes ig1.jpg... 1080x1350). Do not hand-draw slides.
- 7-9 slides: first `hook` (still required; when thumb_feed.jpg exists slides.py uses that thumbnail as ig1.jpg instead), last `cta` (title = the send prompt, e.g. "Ye post us dost ko bhejo jo abhi tak SIP nahi karta"; tool = calculator name). In between, tell the story with `stat`, `compare`, `bars` and `list` slides (a type may repeat). Read the docstring at the top of scripts/slides.py for each field. Keep every text short; numbers come from the article (computed in Python).
- View the images after rendering; if any text looks cramped, shorten it and re-render.
- Video (short.mp4), owner's rule 21 Dec 2026: a REAL Reel with a Hindi voice-over, moving numbers and captions. Never a slideshow of the carousel photos.
  1. `pip install --break-system-packages kokoro-onnx soundfile numpy pillow`
  2. After thumbs.py, write `public/social/<folder>/reel.json` (format: docstring of scripts/voice_reel.py; example: public/social/2026-12-21/reel.json). 5-6 scenes, 18-28 s, scene 1 = `cover` that speaks the answer number, last = `cta` with the send prompt. `say` in Devanagari with numbers in words, `cap` the same line in Hinglish. Spoken numbers, captions and screen numbers must match the article.
  3. `python3 scripts/reel.py public/social/<folder>` (it runs voice_reel.py; the older extra arguments are ignored). The free voice model downloads from GitHub by itself; no paid voice credits.
  4. Check a contact sheet of frames (no cut or overlapping text) and that the audio track exists. If the voice cannot be made, use `--slides` as a fallback and tell the owner.
- THUMBNAILS v5 (owner approved 10 Dec 2026, use for EVERY post): glowing gradient background with soft light rays, a red tag (who it is for), one white line, one tilted highlight sticker, ONE giant outlined number (or labelled A vs B / struck-out old value / short list), a white label sticker. Few words (under ~15 on the cover), very high contrast. NO photos or faces (owner rejected the photo layout), no emoji, no cartoons.
  - COLOUR RULE (owner): every post a different colour; no colour theme may repeat within the previous 7 posts. thumbs.py has 10 themes and picks automatically ("theme": "auto"); never force a theme that was used in the last 7 posts.
  1. Viral research first (section below): note each top video's `thumb_layout` in research.json.
  2. Write `public/social/<folder>/thumb.json` (fields in the docstring of scripts/thumbs.py): `layout` = the winning pattern (big_number, versus, strike, list, news, question), preferably not the one used in the previous 2 posts; `theme` "auto"; `tag` (2-4 words, who it is for); `l1` (white line, 2-5 words) and `l2` (highlight sticker, 2-4 words); the layout's numbers, every number with a short label; `"chart": true` for growth topics.
  3. Run `python3 scripts/thumbs.py public/social/<folder>/thumb.json` BEFORE slides.py and reel.py. It writes cover.jpg (Reel/Short first frame + Reel cover), thumb_feed.jpg (slides.py uses it as ig1.jpg), yt.jpg (1280x720 YouTube) and public/<slug>/cover.jpg (blog og:image, LinkedIn, Telegram; build.py keeps it). reel.py re-runs it automatically when thumb.json exists (same colour is kept).
  4. Look at all four images. 1-SECOND CHECK (write the answers in research.json "cover_check"): (1) Who is it for? (2) What do I lose or gain, in rupees? (3) Is every number labelled? (4) Readable at phone-grid size? (5) Colour not used in the last 7 posts? If any answer is no, rewrite and re-render.
  - No arrow characters (write "se"), no fake "Breaking news", no copying or downloading anyone else's thumbnail; reuse the PATTERN only, in our own words and design.
  - YouTube Shorts take the first frame (cover.jpg) as the thumbnail. yt.jpg is for manual upload / long videos.
  - Instagram and YouTube are posted by the owner by hand: send him cover.jpg, yt.jpg, the carousel images, short.mp4 and the captions/title in the report.

## Style (owner's rule, Dec 2026): simple, neat, clean
- NO emoji anywhere: captions, slides, Telegram, Threads, video text. No cartoon/illustration images. Clean typography only (scripts/slides.py does this).
- Write for retention, like a good teacher: line 1 = a surprising number or question that stops the scroll; then a short story-like flow (situation -> the number -> the twist most people miss -> one clear takeaway). Short lines, plain words, no hype, no ALL CAPS, max 2-3 hashtags at the very end.
- Each carousel slide must make the reader want the next one (open a question on one slide, answer it on the next).

## Viral research BEFORE every post (owner's standing rule, Dec 2026)
Never post first and research later. Every run (morning and evening) does this before writing slides, reel or captions:
0. If `data/viral_research/<slug>.json` already exists (pre-researched), use it and skip the paid calls.
1. vidIQ first (connector "vidIQ", free plan = 150 credits/month, 5 credits per search; it resets on the 3rd of each month):
   - Call `vidiq_balance` (free). Morning run: if totalCredits >= 5, make ONE call. Evening run: make ONE call only if totalCredits - 5 >= 5 x (days left until renewableResetsAt), so the morning runs never run out.
   - The call: `vidiq_instagram_tiktok_outlier_search` with query = the topic in plain words, audienceQuery "Culture/Region: India; Global: false; Demographics: salaried Indian men and women 25-50, personal finance, retirement;", platforms ["instagram"], descriptionLanguage ["en","hi"], datePostedAfter = 6 months ago, resultsPerPlatform 8, sort "outlier_score". (YouTube Shorts outliers do not support Hindi, so do not use vidiq_outliers for Shorts.)
   - Save the useful results to `data/viral_research/<slug>.json` too.
   Fallback (no credits or connector missing): WebSearch (extended) at least 3 queries: "<keyword> shorts", "<keyword> reel hindi", "<topic> viral finance shorts india", plus big Indian finance creators (warikoo, CA Rachana Ranade, Invest Aaj For Kal, Finance With Sharan, Pranjal Kamra, Labour Law Advisor) on the topic.
2. Pick the top 3-5 results with the MOST views/likes visible (open them with WebFetch if counts are not in the snippet). Note for each: title/hook words, the number used, the format (shock number, X vs Y, galti, myth, umar ke hisaab se, rich vs poor), thumbnail layout (number-first, versus split, question).
3. Write public/social/<F>/research.json: {"queries":[...], "top":[{"url","views","hook","format","thumb_layout"}], "chosen_pattern":"...", "why":"..."}.
4. Build the post on the winning pattern: same hook STRUCTURE and thumbnail layout (number-first or VS split via reel.py), carousel angle that matches, caption line 1 in the same style. Our own numbers (computed in Python), our own words, our own design.
5. Never copy, download or re-upload anyone else's image, video, thumbnail or exact title (copyright, and Instagram cuts reach of copied content). Pattern only.
6. In the owner message, add one line: "Viral pattern: <format> (example: <top video title>, <views> views)".

## Viral formats (research, Dec 2026) - pick ONE angle per post and build everything around it
Instagram ranks by watch time, sends (DMs) per reach and likes per reach; send-to-a-friend is the strongest signal. So every post must be something a person forwards to a friend/spouse/parent.
Rotate these proven angles (write the angle name in slides.json as "angle"):
1. "Galti jo 90% log karte hain": one common money mistake + its rupee cost.
2. "Myth vs Sach": a popular belief, then the number that breaks it.
3. "Do log, ek salary": two people (Rahul vs Amit) same income, different choice, shocking difference after N years.
4. "Umar ke hisaab se": 25 / 35 / 45 / 55 table, reader finds his own row (people tag friends of their age).
5. "Sirf X rupaye se": tiny daily/monthly amount -> big result (chai, petrol, EMI comparison).
6. "Ye check karo abhi": 3-step checklist the reader can do in 2 minutes (salary slip, PF passbook, policy).
Rules:
- Hook (slide 1 / first 1.5 s of the reel / first caption line) = a specific rupee number or a pinpointed situation ("35 saal, ₹60,000 salary, abhi tak 0 retirement saving?"). Never a generic title.
- Carousel: 7-9 slides, one idea per slide, each slide ends with a tiny open loop ("Par asli fark yahan hai..."). Last slide: "Is post ko us dost ko bhejo jo ___" (send prompt) + calculator.
- Reel: 15-25 s, the answer number in the first second, a new line of on-screen text every 2-3 s, end on a line that loops back to the start.
- Caption: line 1 = hook number, then 4-6 short lines that tell the story, then ONE comment question, then "Kisi ko bhejna ho to bhej do" + "Save kar lo". 2-3 hashtags max.
- Threads/Telegram: write it like a message from a friend: 3-5 short lines, the number, the twist, no hashtags.
- LinkedIn is built automatically by build.py: one post per day, native text, no link (external links cut LinkedIn reach). You may add `linkedin_text:` in front matter (900-1,300 characters: hook number, short story, takeaway, one question; no links, no hashtags).

## Reach rules (from the Nov 2026 audit)
- Every ig_caption / reel_caption / fb_message asks ONE simple question to comment on, plus "Save kar lo".
- fb_video_description (Facebook Reel) has NO links; links go only in fb_message (photo post).
- Lead caption line = keyword + the answer number.

## Writing rules
- Audience: Indian salaried families, 25–60. Simple Hinglish (Roman script) or Hindi; short sentences.
- 800–1,200 words. Real worked numbers, computed in code, never guessed.
- Educational only: no named stock or fund recommendations, no guaranteed returns (SEBI rules). The disclaimer is added automatically.
- Never repeat a topic or slug already in `content/posts/` or `data/redirects.json` (see "No repeat topics" below).
- Do not use the word "AI" in article copy.

## No repeat topics (owner's rule, 30 Dec 2026)
Two posts that answer the same search question compete with each other on Google and both rank lower. So:
1. BEFORE writing any post (all 5 daily types, and before appending new topics to any plan), list the titles and slugs in content/posts/ and the slugs in data/redirects.json and check the SEARCH QUESTION, not only the slug. Same question = same keyword or the same main answer number in the first line (e.g. two posts that both open with "₹1.5 lakh saal PPF = ₹40.68 lakh after 15 saal").
2. If an existing post already answers it: do NOT write a new post. Add `"covered_by": "<existing-slug>"` to that plan entry, and take the next entry. If the new angle adds real value, add it to the existing post as a section + FAQ and refresh `updated:`.
3. Allowed (different searches): the same calculator with a different amount, salary, age or years (₹5,000 vs ₹10,000 SIP; 15 vs 20 lakh salary tax), and a concept post vs a news post about a new rule. Each must still have its own answer number in the title.
4. Main site first: check https://www.retirementplankaro.com/sitemap-articles.xml and sitemap-calculators.xml. If a main-site article or calculator already targets the same keyword (e.g. "fd laddering", "car loan or cash", "step up sip calculator", "50 30 20 rule"), do not write the blog post: mark the plan entry `"covered_by": "<main-site URL>"`. Allowed: a Hinglish/Hindi long-tail question with its own number that the English page does not answer directly (e.g. "5000 SIP 20 saal mein kitna banega"); it must link to that main page once. (In Dec 2026 the main site 301-redirected 10 blog posts that copied main-site keywords; see rule 6.)
5. MERGING (used by the SEO audit): when two LIVE posts answer the same question, first run `curl -sI https://www.retirementplankaro.com/blog/<slug>/` for both. Keep the one that returns 200 (never one that 301s), and if both are 200 the one with more Search Console clicks or, if unknown, the older one; move every unique section, table, example and FAQ of the other post into it (numbers re-checked in Python), delete the other .md, add `"old-slug": "kept-slug"` to data/redirects.json (build.py then writes a redirect page at the old URL), point all internal links to the kept slug, and refresh `updated:` and `audited:` of the kept post. Never delete a post without adding its redirect. Never change the kept post's slug or date.
6. MOVED TO THE MAIN SITE: the main site (developer's worker) 301-redirects some old blog URLs to main-site articles or calculators. Those posts are not served, so their .md files live in content/moved/ (not built, never audited or edited) and data/redirects.json maps the slug to the full main-site URL. Internal links must point straight to that final URL. If the SEO audit finds that a post in content/posts/ now returns 301 to a main-site page, `git mv` it to content/moved/, add the mapping, replace links to it with the final URL, and audit the next post instead.

## Daily 5 blogs (owner's plan, 28 Dec 2026) - this replaces the topic choice of the older tasks
The site now sells a Stock Market Masterclass (/courses/stock-market/), an F&O Masterclass (/courses/futures-options/) and NISM mock tests (/nism-mock-test/ + 8 certificate pages). Blogs should bring market-related traffic. Every day, 5 new posts, one of each type:
| Time (IST) | Type | Topic list | Social posts? |
|---|---|---|---|
| 6:41 AM | Personal financial planning (retirement, SIP, tax, EPF/NPS/PPF, insurance) | data/seo_plan.json (when used up: research and append new long-tail questions) | Yes (as before) |
| 11:43 AM | Current business news (NEWS post section) | news of the last 48 hours | No |
| 3:17 PM | NISM exam / certification guide | data/nism_plan.json | No |
| 6:41 PM | Finance tricks (legal money hacks, savings, loans, cards, tax) | data/tricks_plan.json | Yes (as before) |
| 8:41 PM | Share market education, fully compliant | data/market_plan.json | No |
Pick the FIRST entry of the list whose slug is not already in `content/posts/` or `data/redirects.json` and that has no `covered_by` field (see "No repeat topics"); use its keyword, slug, title_idea, tool_name and tool_url (put them in the front matter). When a list is used up, research 10 new search-demand topics of the same type and append them.
NEWS, NISM and MARKET posts are blog-only (no post.json, no slides, no reel) and add `linkedin: skip`; they still get a cover: public/social/<D>-news|<D>-nism|<D>-market/thumb.json + scripts/thumbs.py.

### MARKET rules (no SEBI registration: Retirement Plan Karo is NOT a SEBI Investment Adviser or Research Analyst) - apply to MARKET, NISM and NEWS posts
1. Education only. No buy / sell / hold, targets, stop-loss levels, entry/exit, stock or fund picks, "best stocks/funds", "kya ye share lena chahiye".
2. Price data rule (SEBI circular of 8 May 2026, in force from 1 July 2026; replaced the 3-month rule): an education-only person may use market price data only with a lag of at least 30 days. So: no live or recent prices, no "aaj market kyun gira", no Nifty/Sensex levels for tomorrow, no support/resistance, no chart of the last 30 days, and never a security name or code together with price data of the last 30 days. Every market number must be older than 30 days and dated ("31 Oct 2026 ko"). Check each run whether SEBI changed this rule; follow the stricter rule in force.
3. No lists of named listed companies ("top EV shares"); use made-up "Company A" / "MX50 index" examples. Real exchanges, regulators and indices may be named for facts (NSE, BSE, Nifty 50 as an index, SEBI, AMFI).
4. No guaranteed or implied returns: never "pakka munafa", "multibagger", "double paisa", "risk-free", "guaranteed".
5. No tips groups, paid advisory, broker or demat referral links. Our own course / NISM mock test link is allowed as an education product, with the line "Course sirf shiksha ke liye hai, nivesh salah nahi." For any F&O topic also: "SEBI study: FY25 mein F&O ke 91% individual traders ko nuksaan hua."
6. Never claim or hint SEBI registration or NISM affiliation. NISM posts: "Retirement Plan Karo ka NISM se koi sambandh nahi hai; ye mock tests hamare apne banaye sawaal hain." Never copy NISM workbook text or real exam questions; practice questions must be original. Exam facts (fees, pattern, passing marks, validity) only from nism.ac.in, checked each run, with the date.
7. Disclosure box right after the first paragraph and again at the end:
"Zaroori soochna: Yeh lekh sirf shiksha (education) aur jaankari ke liye hai. Retirement Plan Karo aur iske lekhak SEBI-registered Investment Adviser ya Research Analyst nahi hain. Isme kisi share, fund ya security ko kharidne, bechne ya rakhne ki salah nahi di gayi hai. Share market mein nivesh market risk ke adheen hai. Koi bhi nivesh karne se pehle SEBI-registered Investment Adviser se salah lein."
8. "## Data sources" section: each official source (SEBI, NSE, BSE, NISM, AMFI, RBI, Income Tax dept) with link and the date the data refers to. Only URLs that search returned or you opened.
9. Self-check script before publishing: scan for buy/sell/kharid/bech/target/stop loss level/multibagger/pakka/guaranteed/double/best/free/AI/tip/tips group, listed company names, and any price dated within the last 30 days; fix or drop. Never publish a post that fails.
- NEWS posts: business/economy/policy news is fine; company news only when it affects households, explained generally, with no share price, no "share kitna chadhega/girega", and no security name with price data of the last 30 days.

### NISM posts
- 1,300-2,000 words, simple Hinglish, SEO title with the keyword at the start (people search "NISM Series V A", "NISM exam fees"). Answer first (pattern / marks / fees table with the nism.ac.in date), then syllabus in plain words, a 2-4 week study plan, 5 ORIGINAL practice questions with answers and short explanations, common mistakes, ## FAQ (4-5 ### questions), ## Data sources. Link the matching mock test page (tool_url) once near the top ("Test 1 sabke liye khula hai") and once at the end, and 1-2 related blog posts. Never write "free"; never promise passing.

### FINANCE TRICKS posts (6:41 PM, with social files)
- Legal, practical money tricks for salaried families: a number in the title, the trick in the first 2 lines, worked rupee example computed in Python, step-by-step how to do it, when it does NOT work, ## FAQ. Never anything that evades tax, breaks bank or card rules, or needs a referral link. 900-1,200 words. Social files and posting exactly as the evening SEO post (viral research, thumbnail v5, carousel, reel, captions).

## Daily extra posts (owner's instruction, 14 Dec 2026)
Every day: 2 SEO posts (morning + evening, with social files, as above) + 1 NEWS post + 1 DEEP article + an SEO audit of 5 older posts.
NEWS and DEEP posts are blog-only: no slides, no reel, no captions, no post.json (so the GitHub Action posts nothing for them).
Both add `linkedin: skip` to front matter (build.py keeps LinkedIn at one post a day, the morning/evening SEO post).
Both still need cover.jpg: write `public/social/<D>-news/thumb.json` or `public/social/<D>-deep/thumb.json` ("theme": "auto", rules of THUMBNAILS v5) and run scripts/thumbs.py only, which writes public/<slug>/cover.jpg for og:image. Do not create post.json in those folders.

### NEWS post (current business and finance news, simplified)
- Pick ONE hot Indian business/finance news item from the last 48 hours that changes money decisions of salaried families (RBI policy, tax, EPF/NPS/PPF rules, bank rates, fuel/LPG/gold prices, inflation data, budget, big rule changes, market fall/rise explained generally). Find it with WebSearch (Economic Times, Times of India, plus Mint, Business Standard, Moneycontrol, PIB, RBI).
- Confirm every fact with an official source (RBI, PIB, ministry, SEBI, EPFO, PFRDA, Income Tax dept, company filing) or at least two reliable outlets. If not confirmed, choose another news item.
- Write in our own words, simple Hinglish: what happened (2-3 lines), "aapke liye iska matlab" with a worked rupee example computed in Python, what to do / what not to do, one table, ## FAQ with 3-4 ### questions. 600-900 words.
- Title: the search phrase people will type about this news (e.g. "RBI repo rate December 2026: EMI kitni badhegi?"), under 65 characters. Never copy a news headline or any sentence from the source.
- End with `## Sources` listing the news articles (Economic Times / Times of India link if that is where we found it) and the official source, as markdown links. Only links that were opened or returned by search; never invent a URL.
- No stock, fund or IPO recommendations; company news only when it affects households, explained generally.
- Log it in data/news_log.json (date, slug, topic, sources) and never repeat a news topic already in the log unless there is a new development.

### DEEP article (up to ~2,000 words, deep research)
- Topic: FIRST entry in data/deep_plan.json whose slug is not already in `content/posts/` or `data/redirects.json` and that has no `covered_by` field (see "No repeat topics"). If none is left, add 5 new long-tail, high-intent questions (specific amount/salary/age, not a broad guide the main site already covers) and use the first.
- Research first: at least 8 WebSearch queries (official rules, current rates, data from RBI/PFRDA/EPFO/IT dept/AMFI/NSO, plus what top-ranking pages cover and miss). Note sources as you go.
- 1,700-2,200 words, simple Hinglish. SEO title under 65 characters with the keyword at the start; description under 160 characters; keyword in the first 100 words and one ## heading. Direct answer in the first 2-3 lines, then: a summary table, 2-3 worked examples for different people (computed in Python), mistakes to avoid, a step-by-step plan, ## FAQ with 5-6 ### questions, then ## Sources.
- Link 2-3 older blog posts and 1-2 calculators inside the body.

### SEO audit (5 posts a day)
- Pick the 5 posts in content/posts/ with the oldest `audited:` date (posts without `audited:` first, oldest publish date first). data/seo_audit.json keeps the log.
- For each: title under 65 characters with the main keyword at the start and the answer number or year if it helps clicks; description 120-160 characters with keyword + answer number; keyword in first 100 words and one ## heading; direct answer in the first 2-3 lines; FAQ as ### questions; 1-2 internal links to related newer posts; calculator link with UTM; check every rate/rule mentioned is still current (WebSearch; fix with the verified value).
- NEVER change slug, date or file name (URLs must not break). After changes add/refresh `updated: <today>` (only if content changed) and `audited: <today>` in front matter.
- Log in data/seo_audit.json: date, slug, old title, new title, what changed.
- Duplicate check: for each audited post, compare its search question with all other posts ("No repeat topics" rule 1). If another post answers the same question, merge them as rule 5 says and log it in data/seo_audit.json ("merged": old slug into kept slug). The only exception to "never change slug" is a merged post, whose old URL keeps working through data/redirects.json.
