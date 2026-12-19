# The regular clients: a draft to react to (M1)

> **Status: proposal, revised 2026-12-17.** This revision follows Nancy's "Work and clients" decisions of 2026-12-17 (`design/DECISIONS.md`, `design/STORY_CONCEPT_V2.md`). What those decisions settle is marked **(decided)**; everything else is still a proposal for Nancy to accept, change or drop. It is design only: no code and no simulation runs. The numbers are the frozen ones (`design/SIM_BASELINE.md` §3.3, §3.6, §3.8 and `regular_clients` in `data/economy.yaml`). Where a habit seems to want a different number, it is listed under "Would need a number change", not used. Company names and the jobs' subjects are placeholders. Net pay on the sample cards is worked out from the frozen rates (words × rate × 1.10 for a regular client × 0.78 after tax), as an illustration.

## What the frozen numbers already say

| | A, the regular agency (Marit) | B, the direct client (Teodor) | C, publishing (Ines) |
|---|---|---|---|
| Type | standard agency | direct client | slow agency |
| Habit job | 90% chance a week, Monday ± 1 day | 80% chance a week, Thursday ± 1 day | 45% chance a week, any weekday |
| Sizes | small 15%, medium 70%, large 15% | always small (500–1,500 words) | medium 70% (3,000–6,000 words), large 30% (10,000–20,000) |
| Kind | standard, then post-editing from a day drawn in 8–21 | standard | standard |
| Rate | +10% over its type | +10% over its type | +10% over its type |
| Pays | 5 days after delivery | 2–3 days after delivery (its type's terms) | 10 days after delivery |
| Late | like everyone: 20% of payments arrive 3–7 days late | same | same |
| Missed deadline | −20% on that job; for 14 days, half its offers are lost and the rest pay × 0.9 | same | same |
| Declined habit job | nothing (offers expire after a day) | nothing | nothing |
| Fixed story beats | the week-2 story job (day 8, 9,000 words, paid day 33; declining halves A's offers for the run); the switch to post-editing | the day-1 job (1,200 words, due end of day 2, paid day 4) | the urgent commission (day 29, 6,000 words, due end of day 32, rush, +25%, paid within 5 days; declining ends C's offers and +4 L) |
| Never | rush jobs (a simulator choice) | rush jobs | rush jobs (except the urgent commission) |

Two things in that table matter for everything below:
- **Declining a habit job has no mechanical cost**, so every reaction to a "no" is story only (tone, what they say next). A player must never be punished for declining in a way the simulation didn't model.
- **Lateness is random and the same for everyone.** A client can't be "the one who pays late" without a number change. What can differ is how each one *behaves* when a payment is late: what they say, and when.

## The work app (decided), and how the clients live in it

**(decided)** All paid work lives in one work app. Offers are **cards**: client, size, net pay, deadline, payment terms, and when the offer expires. The inbox separates **one-off offers** from the **regular clients**, whose **threads** hold their messages and their job invitations (also cards). An accepted job goes to the planner's list; a delivered job's invoice goes to the money app's "money owed". Her messages stay in his personal messaging. Calls still happen on the phone, like Marit's on day 8.

A job invitation in a regular client's thread looks like this (proposal for the fields' order; the content is the decided set):

```
┌ Job invitation · Kestrel Language Services · Marit ──────┐
│ User guide update (medical devices)                      │
│ Medium · 4,800 words · about 15 h                        │
│ Net $412 · due Thu, end of day                           │
│ Paid 5 days after delivery                               │
│ Reply by the end of today                    [Accept] [Decline] │
└──────────────────────────────────────────────────────────┘
```

*Proposal:* the card is the same for everyone (one format, as decided); the **message above the card** is where the client's voice lives. A regular client's card carries a small mark of the thread it came from, so the planner's list and the money app can show "Marit", "Teodor" and "Ines" by name.

## One-off work (decided in outline; details proposed)

**(decided)** One-off work is impersonal, as it is in the industry, and sits in its own part of the inbox:
- **Agencies he's registered with:** an agency name and a project manager who changes ("Hi, I'm covering for Sam this week"). These are the frozen *standard agency* and *slow agency* offers.
- **Job-board notifications:** terse, automatic ("New job matching your profile: EN→XX, 2,300 words, due Friday").
- **Short notes from strangers who were recommended to him** ("Ana Petrović gave me your name, I hope that's all right"). *Proposal:* these are the frozen *direct* offers; they pay fastest, which fits a small business or a person paying directly.

**(decided)** Offers last a day. There is no first-to-click race. *Proposal for the story:* a card left until the end of its day closes. Most simply say "expired"; now and then (story only, no different rule) a closed card says "taken by another translator", so the market feels populated. The same card format carries the frozen tags: **rush** (shorter deadline, better rate) and **post-editing** (more words, lower rate).

*Proposal:* one-off cards never have a thread and never write back after delivery beyond a one-line receipt ("Received, thanks"). The contrast is the point. In the one-off part of the inbox he is one translator among many. In the regular threads he is someone they know.

## The idea behind the three (proposal)

Each regular client sits at a different point on the game's line between **standard results** and **expression** (`STORY_CONCEPT_V2.md` → "Themes"), without anyone arguing about it:
- **A** is the pipeline: reliable, fast, consistent. It's where "the weather" arrives first, as post-editing. Standard results done well still matter, and Marit knows it.
- **B** is a person with a voice of his own, who hires a translator so that he still sounds like himself in another language. Small jobs, but the ones where the *how* is the whole point. Over the run he becomes a friend at a distance **(decided)**.
- **C** is the short paid work around books **(decided)**: samples, synopses and reader's reports. It is the closest the paid work comes to his own project, and it still isn't his project.

None of them involves her storyline. None of them offers anything for his book during the run.

## How the story pools work (decided in outline; details proposed)

**(decided)** The fixed story beats stay fixed: the day-1 job (B), the week-2 story job (A), the switch to post-editing (A), the urgent commission (C). The stories that replace habit jobs come from a small pool per client (three or four each), drawn per run, preferring ones the player hasn't seen in earlier runs.

*Proposal for the rules:*
- **A pool story is a habit job in different clothes.** The habit job is drawn exactly as frozen (the week's chance, the weekday, the size, the kind, the pay). Only then is a story attached, if one fits. So size and timing follow the habit job's own distribution by construction, and the simulation is untouched.
- **Each story says which sizes it fits** (and, for A, whether it works before or after the post-editing switch). A story waits for a habit job it fits; if none comes up, it simply doesn't appear this run.
- **How many per run:** at the start of a run, draw **2 stories for A, 2 for B, 1 for C** from their pools, weighted towards ones not seen in earlier runs (a seen story gets, say, a quarter of an unseen one's weight). With roughly 5 A jobs, 4–5 B jobs and 2–3 C jobs in a run, most habit jobs stay plain, and the stories stand out.
- **No story repeats within a run.** A small record of which stories a player has seen is kept between runs. It's story state only.
- **Conditions are allowed, as story only.** A story may require something the player did (e.g. delivering the week-2 job on time). If the condition isn't met, it waits like a story whose size didn't come up.

Story-only extras (no job attached) are listed separately for each client.

---

## A — the regular agency

### Who they are
- **The agency:** a mid-sized translation agency with a steady flow of corporate and technical work (manuals, internal communications, product updates). Placeholder name: *Kestrel Language Services*.
- **Contact: Marit**, project manager. She has worked with him for years, since before the move; she gave him some of his first regular work. Busy, kind in a brisk way, and very good at her job.
- **Voice:** short messages, subject lines that do the work. The card carries the numbers, so her message is a line of context and the glossary. She signs off with "M." and uses one exclamation mark a week, at most.
- **What she cares about:** reliability, turnaround, consistent terminology. A job delivered on the day she was told, with the glossary followed, is the best compliment she knows how to give back.

### Her thread (sample, proposal)
> **Mon 9:12 · Marit:** New one from the medical devices client. Glossary attached, same as last time. M.
> *[Job invitation card: medium, 4,800 words, net $412, due Thursday, paid 5 days after delivery, reply by today]*

> **Fri 16:40 · Marit:** Got the delivery, thanks. Client already asked if "you" will do the next one too. M.
> *[The invoice appears in the money app's "money owed" with its date.]*

> **(late payment, on the expected day) · Marit:** Heads up — accounting tells me the transfer for the user guide slipped. New date's in the system. Sorry, that one's on us, not you. M.

### Habits, inside the frozen numbers
- **When:** almost every week (90%), early in the week. The frozen rule is Monday ± 1 day, kept to weekdays, so in practice it's Monday about two weeks in three and Tuesday otherwise. *Learnable:* her thread shows the invitation cards lining up at the start of each week, and each one opens with "New one…".
- **Sizes:** mostly medium (a few days of work), now and then a small top-up or a large manual. *Learnable:* the card states size and hours; after a few weeks the thread itself shows "mostly medium".
- **Payment:** fast for an agency, 5 days after delivery; the card says so every time. When a payment is late (the shared 20%), **Marit tells him before he has to ask**, in her thread, on the day the money was expected. It changes no number: the money app already shows the late payment; her message is the story around it.
- **Missed deadline (frozen: −20% on the job, 14 days of fewer and lower-paid offers):** Marit doesn't scold. She writes one line ("Client noticed. Let's talk about capacity before the next one.") and then her Mondays get rarer for two weeks. *Learnable:* the gap is visible in her thread, and so is its end: after 14 days a "New one…" arrives as before.
- **Declined habit job (no mechanical cost):** the card closes as declined, and she replies "No problem, I'll ask around. M." *Proposal:* if he declines three A jobs in a row, Marit asks once, kindly, whether he's okay or just busy: story state only, no fewer offers.

### Fixed beats, as scenes
**The week-2 story job (day 8).** Monday morning, Marit **calls** instead of writing, which she never does (a call in working hours counts as an interruption by its length, so its time comes from the share of work time the simulation already reserves for interruptions). It's a big one for her biggest client: 9,000 words, a deadline by the normal formula, and she's honest about the catch: the end client pays on its own long cycle, so the money lands on **day 33**, not in 5 days. She doesn't pressure him; she says she asked him first because she trusts him with it. After the call, the invitation card appears in her thread, its payment line reading "paid on day 33", so the choice is made on the same card as every other job. The choice is the frozen one: take it (the squeeze of weeks 2–4) or decline (allowed; A's offers halve for the rest of the run). If he declines, Marit is gracious ("Understood. I'll keep you in mind.") and the halving shows through fewer Mondays, never through a punishment scene. Day 33 goes on his calendar as one of the story-sized payments, so the long wait is visible from the start.

**The switch to post-editing (a day drawn in 8–21).** A short message in her thread on an ordinary day: the agency's big clients now send most text pre-translated, and her jobs will be post-editing from now on ("Same glossaries, more words, different rate. I'd rather keep you on these than not."). She isn't apologetic and isn't excited; it's the weather, and she is telling him early because she respects him. From then on, A's cards carry the post-editing tag (more words per hour, less per word, lower hourly). In the journal's objective part it's one line; his own review can say what it means to him (the +5 L). *Proposal:* the scene never blames a tool or a person. If the player asks Marit what she thinks, she says something true and small: someone still has to know when the sentence is wrong.

### Story pool (replaces A habit jobs; proposal)
1. **Asked for by name** (medium; requires the week-2 job delivered on time). The same end client again: "they asked for you by name". A callback from the story job, earned by being reliable. Works before and after the switch.
2. **The rebrand** (any size). An end client renamed every product. Before the switch, it's a terminology job where consistency is the whole job; after it, a machine draft that kept the old names throughout, which he catches. Marit: "This is why I send these to you."
3. **The recall notice** (small). A short safety notice that must go out the same week. Not a rush job (A never sends rush), but Marit's message is unusually careful: "Small one, but it has to be exactly right." A few hours where precision matters more than speed.
4. **The annual manual** (large). The long one, split into a schedule in the brief. Halfway through, Marit checks in once ("How's it going? No change needed, just asking."). Story only. It makes a large job feel like a stretch with a person on the other end.

### Story-only extras (A)
- **The day-33 message.** On the day the story-job payment lands, Marit writes: "It finally came through. Thanks for waiting on this one with me. M." No money beyond the frozen payment; a small beat on a day that's already full (rent was day 31, her deadline was day 32).

---

## B — the direct client

### Who they are
- **The client:** a small family business that sells abroad, run by **Teodor**, who writes most of the texts himself: product descriptions, a monthly newsletter, the odd letter to a supplier. Placeholder business: *a small tea-and-ceramics shop with an online store*, in another city.
- **Contact: Teodor**, the owner. Warm, curious, a little chaotic. He found the character through a friend of a friend and has stayed because, in his words, "the translated version still sounds like me."
- **Voice:** long, friendly messages with too many exclamation marks, a story before the request, and the attachment sometimes forgotten in the first message. His text comes with notes in the margin ("this joke is important!!").
- **What he cares about:** sounding like himself. He doesn't know the word "localisation"; he knows when a sentence has lost his voice. Of the three clients, B is where the character's craft is most visible, in small jobs.

### His thread (sample, proposal)
> **Thu 10:05 · Teodor:** Good morning!! The autumn newsletter is ready (I think). The part about my grandmother's teapot must stay funny please. Attaching now…
> *[Job invitation card: small, 900 words, about 3 h, net $108, due tomorrow, paid 2–3 days after delivery, reply by today]*

> **Thu 10:07 · Teodor:** …now actually attaching.

> **(late payment, on the expected day) · Teodor:** I am so sorry, I paid the wrong invoice number and the bank sent it back. Fixed now, it should come in a few days. How is the little creature?

### Habits, inside the frozen numbers
- **When:** most weeks (80%), late in the week: Wednesday, Thursday or Friday, equally often (Thursday ± 1). *Learnable:* his thread fills up mid-morning in the second half of the week, and the jobs are always small enough to fit around other work.
- **Sizes:** always small (500–1,500 words, a few hours). *Learnable:* B never sends anything big; his cards are the ones that keep money moving between larger jobs.
- **Payment:** the fastest there is: 2–3 days after delivery, as a direct client. When a payment is late, it's because of **his own small mistakes** (the wrong reference, a holiday at the bank), and he apologizes at length in his thread on the expected day; the money app shows the new date as usual.
- **Missed deadline (frozen consequences):** Teodor is understanding in words ("Life happens! Don't worry!") and the frozen cool-down shows as fewer Thursdays for two weeks. *Proposal:* the first message after the cool-down mentions he "used a machine translation for the last one, and it didn't sound like me" — a quiet, true line about the weather and about why he hires a person, not a complaint about either.
- **Declined habit job (no mechanical cost):** "Of course! Next time!" and, often, a question about the creature.

### Fixed beat, as a scene
**The day-1 job (the tutorial).** The first morning after the confession scene. Teodor's message arrives in his thread: he's heard the character moved and is so happy, and here's a small one to start, with the first invitation card of the game below it: a 1,200-word page for his online store, due at the end of day 2. The tutorial uses this card to teach the work app (what each line on a card means, accept and decline), the planner (the accepted job lands on the list; drag it onto the day, see its hours and the busy-day line), net pay (the card shows net, as on Normal), and delivery: when it's delivered, Teodor replies within minutes, the invoice appears in the money app's "money owed" with **day 4** as its date, and on day 4 the first money in the new city arrives. *Proposal:* while he's delivering, Teodor calls to say thank you and hears the creature in the background; he asks about it, and that question becomes the thread that grows into the friendship (below).

### The friendship at a distance (decided; details proposed)
**(decided)** They live in different cities and never meet, but over the run Teodor becomes a friend. At some point he starts writing **outside work**, which marks the moment; story-only, a friendship of the character's own, outside her storyline.

*Proposal for how it builds:*
- **Weeks 1–3:** work messages, each with a line about the creature ("How is the little one?"). The player can answer with a sentence about the creature or just the work, as a quick reply. It's story state only.
- **The moment (weeks 4–5):** a message in his thread with no card under it — a photo of the shop's new cups, with the creature drawn on one ("My daughter drew it from your description. It's not for sale. It stays on the shelf behind the counter, so the little one is in the shop too."). *Proposal:* it arrives after he has delivered at least three B jobs; a missed deadline delays it by the cool-down, never cancels it. It's reachable by any player who keeps working with him, because a friendship shouldn't be a reward for perfection.
- **After it:** now and then a message that isn't work (a customer's funny email, the shop's window in the rain). The player can reply briefly. On a heavy day, not replying is fine: Teodor never complains.
- **The ending** can mention him: a cup on the shelf, a message on day 42. Never a visit.

### Story pool (replaces B habit jobs; all small; proposal)
1. **The letter to a friend.** Teodor asks him to translate a short letter to a supplier who became a friend, or a toast for a family occasion abroad. An expression job in miniature, and a chance to show, in a short choice of phrasing, what the character does that a machine doesn't.
2. **The teapot newsletter.** The newsletter where the joke is the whole point; the brief is mostly margin notes. If the player picks the phrasing that keeps the joke, Teodor's reply quotes it back, delighted.
3. **The review reply.** A customer abroad left a harsh review; Teodor wants to answer kindly without sounding like a form letter. Translating tone, not words.
4. **The new cups.** The product page for the new cups. If it comes up before the friendship moment, the later photo has a setup; if after, he says "the ones from the photo!".

---

## C — publishing

### Who she is
- **Where she works (decided: one of two):** Ines works in publishing, either in a **literary agency's rights department** or as an **editor at a small publisher**. *Proposal:* the rights department at a small literary agency (placeholder: *Lindqvist & Ortega Literary Agency*). Rights departments sell books to foreign publishers, so they need exactly this work: samples to show a book's voice, synopses for catalogues, and reader's reports on books they're considering. The small-publisher version works the same way with "the editorial board" in place of "the foreign publisher". See the open questions.
- **Contact: Ines**, rights coordinator. Precise, formal, quietly funny once you know her. She has been patient with him (she waited for him to settle after the move before sending anything big), which is why her day-29 request is hard to refuse.
- **Voice:** full sentences, a greeting and a sign-off every time, briefs as attached PDFs with the book's details and the date the material is needed by. She apologizes for the payment schedule before anyone complains about it.
- **What she cares about:** getting the voice of a book across in a few pages. A sample that makes a foreign editor want to read on is the job; a report that tells her honestly whether a book works is worth more to her than a flattering one.
- **(decided)** She is the person closest to his own book. Translators pitch books with a synopsis and a sample, so she might read his after the run, never as a deal during it.

### Her thread (sample, proposal)
> **Wed 11:30 · Ines:** Dear [name], I hope the move has settled. We're preparing material for a memoir we represent: a synopsis and a sample of the first two chapters for our autumn rights list. Details attached. As always, our accounts department pays ten days after delivery; I apologize in advance. Best regards, Ines
> *[Job invitation card: medium, 5,000 words, about 16 h, net $429, due next Tuesday, paid 10 days after delivery, reply by today]*

> **(on delivery) · Ines:** Received with thanks. Our agent's only comment was "I'd keep reading", which is the comment we hope for. Invoice logged. Ines

> **(late payment, on the expected day) · Ines:** I'm sorry to write with this: accounts missed this month's batch for your invoice. I've asked them to include it in the next run and will tell you the moment it's sent. Ines

### Habits, inside the frozen numbers
- **What she sends (decided):** sample translations, synopses and reader's reports, irregular and to deadlines, paid slowly. *Proposal for how they map onto the frozen sizes:*
  - **medium (70%, 3,000–6,000 words):** a sample of a chapter or two, a synopsis with a short sample, or a reader's report on a book;
  - **large (30%, 10,000–20,000 words):** an extended sample for a publisher who's almost decided, or a set of reports for a rights list.
  - A report's card shows its work as the frozen word count, written as the equivalent work (hours on the card are what matters to the player). See the open questions.
- **When:** about every other week (45% a week), on any weekday. C has no fixed day in the frozen numbers. *Learnable:* the rhythm, not the weekday: "Ines writes about twice a month, and when she does it's days of work." Her thread shows the gaps; the player learns to keep room for a C job without being able to predict the day.
- **Sizes:** never small. *Learnable:* every card from her says medium or large, and her brief always names the date the material is needed for (a rights meeting, a catalogue).
- **Payment:** slow, 10 days after delivery (faster than other slow agencies' 14), always explained in advance. When a payment is late, **Ines writes first**, formally, with the reason (a missed batch). *Proposal:* the player learns that C's money is slow but predictable in its explanations, which matters for planning the day-31 rent.
- **Missed deadline (frozen consequences):** Ines writes one courteous, slightly cooler message ("We sent the material without the sample in the end.") and her next brief comes later than usual. *Learnable:* her tone and a gap in her thread; after 14 days, the usual "I hope you are well" returns.
- **Declined habit job (no mechanical cost):** "Thank you for letting me know promptly." That's all, and that's the point: she values a clear no. *Proposal:* declining early (the same morning) gets a warmer line than letting the card expire, as story state.

### Fixed beat, as a scene
**The urgent commission (day 29): a sample due for a book fair (decided).** Monday of the convergence week, early. Ines writes, for once without the full greeting: a foreign publisher wants to see a sample of a novel the agency represents before the book fair, the translator who was doing it has fallen ill, and the material has to leave by the **end of day 32**. The fair doesn't move. Below her message, the card: **6,000 words, rush, +25% over her usual rate (net about $644), due end of day 32, paid within 5 days** ("I have already spoken to accounts"), which lands the money before the day-40 lease decision. She also says the true thing: she's asking him because he has been reliable, and she will understand a no.
- *How it plays:* the planner shows the collision honestly: her deadline evening is the same day, and from day 30 the creature needs the vet and extra care. Players who saw week 5 coming (his savings thoughts in week 4, her crunch on the calendar) may have room; players who start the commission on day 29 can finish it before day 32.
- *If he accepts:* the commission is a rush job with its stress cost; delivering it on time brings a short, warm reply from Ines ("It went out this morning. Thank you.") and the money within 5 days. *Proposal:* after the fair (week 6), one story-only line: the publisher asked for the full manuscript. It isn't his book and earns him nothing more; it's a small proof that the work mattered.
- *If he declines:* frozen consequences: C's offers stop for the rest of the run, and +4 L (a regular client lost). *Proposal:* Ines thanks him for being honest and wishes him well, without guilt. The loss is his own feeling, shown in his review, not something she makes him feel. The weight of the +4 L is that he liked working with her.

### News from publishing (decided; details proposed)
**(decided)** Knowing the book he's translating, Ines passes on news she hears. Any opportunity points **beyond the run**, and the ending can pick it up; story-only, never a deal.

*Proposal:*
- **One news message**, in weeks 3–4, as a short postscript under an ordinary message, or on its own if no C job comes up: a cultural institute's translation programme is looking for new books and translators from his language, and "the next round opens in spring". No deadline inside the 42 days, no application to fill in, nothing to do now. She mentions it because she knows the book, not because she expects anything.
- **If C's offers stopped** (the urgent commission declined), the news still arrives once, briefly and kindly, if it hasn't yet: she bears no grudge, and his book's future shouldn't depend on one week.
- **The ending can pick it up:** whether he plans to apply in spring, or to send Ines a sample once the book is done. Both stay beyond the run, and neither depends on finishing the book: "a balanced life without the book is still a good ending".
- This replaces the earlier "publisher's note" idea.

### Story pool (replaces C habit jobs; proposal)
1. **The honest report** (medium). A reader's report on a novel the agency is considering. The book is good but not for them; the player chooses how frankly to say so. Ines's reply values the honesty ("This saves us a season.").
2. **The re-translation sample** (medium or large). A sample to show that an older book, whose first translation was weak, could "read like a book this time". It's paid work that feels close to his own project, which can lead to a journal thought about the difference between this and the book that's his (story state only).
3. **The catalogue synopses** (medium). Several short synopses for the rights catalogue. Small texts where every line has to sell a whole book. Ines sends one back with a single word changed and "perfect now", a glimpse of how she works.
4. **The long sample** (large). An extended sample for a foreign editor who's almost convinced. Ines forwards the editor's one-line question halfway through, so the large job has a person waiting on it.

---

## How the player learns the habits (proposal)

- **The threads are the history.** Each regular client's thread keeps every message and every card, accepted, declined or expired. Scrolling back shows the rhythm: Marit's cards at the start of each week, Teodor's late in the week, Ines's about twice a month with gaps between.
- **The card states the terms every time.** "Paid 5 days after delivery" (A), "2–3 days" (B), "10 days" (C). The player doesn't need to remember them, and soon doesn't need to read them.
- **Their voice is the tell.** The message above the card is in each client's own voice, so a glance at the inbox says who wrote and roughly what's coming (Marit's "New one…", Teodor's story before the request, Ines's greeting and attachment).
- **The money app's history.** Each payment record carries the client's name, so the player can see that A pays in about 5 days, B in 2–3, C in 10, and that late payments are scattered across all three. This is information the app already holds.
- **Rhythm over certainty.** A is "Mondays", B is "Thursdays", C is "about twice a month, always days of work". The habit jobs are still random draws; the player learns odds, not a timetable.
- **Cool-downs are visible.** A missed deadline shows as a change in tone and a gap in that client's thread, with a clear return after 14 days.
- **One-off work looks different on purpose.** One-off cards sit in their own list, from senders who change. The contrast teaches, without a tutorial line, why the regular clients matter.

## Would need a number change (not proposed for adoption; listed for Nancy)

- **C on a usual weekday** (e.g. "after the Tuesday rights meeting", Wednesday ± 1). The frozen `usual_weekday` for C is "any weekday"; giving C a day would make its habit easier to learn.
- **Reader's reports priced per report** (a flat fee) instead of per word. Real reports are often paid that way; the frozen economy pays every job by words, so the draft shows a report as its word-count equivalent.
- **Per-client lateness** (e.g. A never late, B late only through small mistakes but more often, C late only by batch). The frozen 20% late share and 3–7 days are the same for every client.
- **B occasionally sending a medium job** (e.g. a catalogue twice a year). B's sizes are frozen at small only.
- **Fixed deadlines per client** (e.g. B's jobs always due the next Monday). Deadlines follow the shared formula.
- **A declined habit job thinning that client's offers** (e.g. after three declines). In the frozen numbers, declining a habit job costs nothing.
- **An advance notice that changes the odds** (e.g. Marit's Sunday "for tomorrow" message only when a job really follows). A message that states a coming job ahead of time is information, not hours or money, but it lets players plan around a draw the simulated players couldn't see; whether that matters should be checked before it becomes a rule.

## Would need a sim check (adds hours or money)

- **A follow-up job on top of the habit jobs** (e.g. the week-2 end client sending a second job in week 4 in addition to A's habit job). Adds hours and money in the weeks where the squeeze is meant to be felt.
- **A referral from Teodor** (a friend's business becoming a fourth occasional client). Adds offers, and direct clients pay fastest, which moves the cash path. (With Teodor now a friend, this is the most tempting one; it still needs the check.)
- **A tip or a bonus** (e.g. Teodor paying extra for the letter to a friend, or C paying a bonus for the urgent commission). Adds money, and the urgent commission's trade-off with savings is tuned (§3.8, §3.9).
- **Excluded, not just unchecked:** Ines commissioning a sample or synopsis **of his own book** during the run, or anything that turns the news from publishing into a deadline or a payment inside the 42 days. The book stays self-initiated, with no contract and no payment during the run. Listed only so it's clear it was considered.

## Open questions for Nancy

1. **Ines's workplace:** the rights department of a literary agency (the draft's choice: samples, synopses and reports fit it most directly) or an editor at a small publisher?
2. **Reader's reports on a card:** is showing a report as its frozen word-count equivalent (with the hours) acceptable, or should reports be mostly left out of the habit jobs, leaving samples and synopses, which are naturally counted in words?
3. **Story pools per run:** are 2 stories for A, 2 for B and 1 for C per run the right amount (most habit jobs stay plain), and is a "seen in earlier runs" weight of about a quarter right?
4. **Teodor's moment:** after three delivered B jobs, in weeks 4–5 (the draft's proposal: reachable by anyone who keeps working with him), or tied more closely to how the player answered his questions about the creature?
5. **"Taken by another translator":** fine as an occasional story label on expired one-off cards, or should expired cards always just say "expired", to avoid any feeling of a race?
