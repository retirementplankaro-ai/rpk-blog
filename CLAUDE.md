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
- Topic: take the FIRST entry in `data/seo_plan.json` whose slug is not already in `content/posts/`. Use its slug, tool and tool_name. Only if every entry is used, pick a new long-tail question people search (e.g. "₹X SIP Y saal mein kitna banega", "X lakh salary par kitna tax") and append it to the plan.
- Put the exact `keyword` near the start of the title, in the description, in the first 100 words and in one `## ` heading. Title under 65 characters if possible.
- Answer the search question in the first 2-3 lines (the direct number), then explain. Searchers want the answer fast.
- Use the plan's `faq` questions as `### ...?` headings in `## FAQ` (add 1-2 more).
- Link 1-2 older related posts inside the body (`/slug/`), plus the calculator. build.py also adds a "Ye bhi padhein" block automatically.

## Instagram is MANUAL (owner's choice, 4 Dec 2026)
- Never post to Instagram automatically: not through the GitHub Action (data/social_config.json has "instagram": false), not through Windsor, vidIQ or any other tool. Facebook, Threads, Telegram, LinkedIn and the blog continue as before.
- Still make the carousel images, short.mp4, cover.jpg, ig_caption and reel_caption, and send them to the owner (SendUserFile + the caption text) so he can post them himself.

## Carousel images (always use the template)
- Write `public/social/<folder>/slides.json` and run `python3 scripts/slides.py public/social/<folder>/slides.json public/social/<folder>` (makes ig1.jpg... 1080x1350). Do not hand-draw slides.
- 7-9 slides: first `hook` (still required; when thumb_feed.jpg exists slides.py uses that thumbnail as ig1.jpg instead), last `cta` (title = the send prompt, e.g. "Ye post us dost ko bhejo jo abhi tak SIP nahi karta"; tool = calculator name). In between, tell the story with `stat`, `compare`, `bars` and `list` slides (a type may repeat). Read the docstring at the top of scripts/slides.py for each field. Keep every text short; numbers come from the article (computed in Python).
- View the images after rendering; if any text looks cramped, shorten it and re-render.
- Video (short.mp4): ALWAYS make it with `python3 scripts/reel.py public/social/<folder> "<top line>" "<big number>" "<unit>" "<green pill>" "<bottom line>" "<header>"` (read its docstring). It opens on the answer number full screen, adds zoom motion and an original music bed. Never make a silent padded slideshow: those got 90% skip in 3 s.
- THUMBNAILS v4 (owner's rule, 5 Dec 2026): every post gets a DIFFERENT thumbnail, modelled on what is winning that day for that topic. One spec makes all four covers:
  1. Viral research first (section below): in research.json note each top video's `thumb_layout`. Also look at 3-4 current YouTube outliers on the keyword (vidIQ outliers, language "hi", then vidiq_get_images) and note their layout too.
  2. Write `public/social/<folder>/thumb.json` (fields in the docstring of scripts/thumbs.py): `layout` = the layout of the winning pattern (big_number, versus, strike, list, news, question), NOT one used in the previous 2 posts (thumbs.py warns); `theme` = "auto" (rotates 6 colour themes, never the same as the last 2 posts); `tag` (who it is for), `headline` (consequence + number, highlight in *stars*), and the layout's numbers, every number labelled.
  3. Run `python3 scripts/thumbs.py public/social/<folder>/thumb.json` BEFORE slides.py and reel.py. It writes cover.jpg (Reel/Short first frame + Reel cover), thumb_feed.jpg (slides.py uses it as ig1.jpg), yt.jpg (1280x720 YouTube) and public/<slug>/cover.jpg (blog og:image, LinkedIn, Telegram; build.py keeps it). reel.py re-runs it automatically when thumb.json exists.
  4. Look at all four images. 1-SECOND CHECK (write the answers in research.json "cover_check"): (1) Who is it for? (2) What do I lose or gain, in rupees? (3) Is every number labelled? (4) Readable at phone-grid size? If any answer is no, rewrite and re-render.
  - reel.py args stay the same (see its docstring); `<header>` is the line shown above every slide in the video, so use the thumb.json headline there.
  - Same rules as before: no emoji, no cartoons, no arrow characters (write "se"), no fake "Breaking news", no copying or downloading anyone else's thumbnail; we reuse the PATTERN only, in our own words and design.
  - YouTube Shorts take the first frame (cover.jpg) as the thumbnail; the API cannot set a custom Shorts thumbnail. yt.jpg is for long videos or manual upload.
  - FACE (10 Dec 2026): every top Reel cover in this niche shows a real person big, with 3-6 bold words on top. When the owner sends photos, run `python3 scripts/make_face.py <photos>`: it cuts the person out into assets/brand/faces/face_N.png. From then on thumbs.py automatically draws the face layout (text on top, the owner big at the bottom, a different photo each post) for the Reel cover and the feed cover. Never use a stranger's, stock or AI-generated face as if it were the owner.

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
- Never repeat a topic or slug already in `content/posts/`.
- Do not use the word "AI" in article copy.
