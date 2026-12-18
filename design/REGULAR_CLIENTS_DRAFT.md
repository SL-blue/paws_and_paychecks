# The regular clients: a draft to react to (M1)

> **Status: proposal.** Everything in this file is a proposal for Nancy to accept, change or drop; nothing here is decided. It is design only: no code and no simulation runs. The numbers are the frozen ones (`design/SIM_BASELINE.md` §3.3, §3.6, §3.8 and `regular_clients` in `data/economy.yaml`). Where a habit seems to want a different number, it is listed under "Would need a number change", not used. Names, companies and jobs are placeholders.

## What the frozen numbers already say

| | A, the regular agency | B, the direct client | C, the slow publisher-side agency |
|---|---|---|---|
| Type | standard agency | direct client | slow agency |
| Habit job | 90% chance a week, Monday ± 1 day | 80% chance a week, Thursday ± 1 day | 45% chance a week, any weekday |
| Sizes | small 15%, medium 70%, large 15% | always small (500–1,500 words) | medium 70%, large 30% |
| Kind | standard, then post-editing from a day drawn in 8–21 | standard | standard |
| Rate | +10% over its type | +10% over its type | +10% over its type |
| Pays | 5 days after delivery | 2–3 days after delivery (its type's terms) | 10 days after delivery |
| Late | like everyone: 20% of payments arrive 3–7 days late | same | same |
| Missed deadline | −20% on that job; for 14 days, half its offers are lost and the rest pay × 0.9 | same | same |
| Declined habit job | nothing (offers expire after a day) | nothing | nothing |
| Story beats | the week-2 story job (day 8, 9,000 words, paid day 33; declining halves A's offers for the run); the switch to post-editing | the day-1 job (1,200 words, due end of day 2, paid day 4) | the urgent commission (day 29, 6,000 words, due end of day 32, rush, +25%, paid within 5 days; declining ends C's offers and +4 L) |
| Never | rush jobs (a simulator choice) | rush jobs | rush jobs (except the urgent commission) |

Two things in that table matter for everything below:
- **Declining a habit job has no mechanical cost**, so every reaction to a "no" is story only (tone, what they say next). A player must never be punished for declining in a way the simulation didn't model.
- **Lateness is random and the same for everyone.** A client can't be "the one who pays late" without a number change. What can differ is how each one *behaves* when a payment is late: what they say, and when.

## The idea behind the three (proposal)

Each regular client sits at a different point on the game's line between **standard results** and **expression** (`STORY_CONCEPT_V2.md` → "Themes"), without anyone arguing about it:
- **A** is the pipeline: reliable, fast, consistent. It's where "the weather" arrives first, as post-editing. Standard results done well still matter, and Marit knows it.
- **B** is a person with a voice of his own, who hires a translator so that he still sounds like himself in another language. Small jobs, but the ones where the *how* is the whole point.
- **C** sits next to books: careful, slow, proud of getting it exactly right. It is the closest the paid work comes to his own project, and it still isn't his project.

None of them involves her storyline. None of them offers anything for his book.

---

## A — the regular agency

### Who they are
- **The agency:** a mid-sized translation agency with a steady flow of corporate and technical work (manuals, internal communications, product updates). Placeholder name: *Kestrel Language Services*.
- **Contact: Marit**, project manager. She has worked with him for years, since before the move; she gave him some of his first regular work. Busy, kind in a brisk way, and very good at her job.
- **Voice:** short messages, subject lines that do the work, clear numbers. Briefs are a bullet list: word count, deadline, the client's glossary, "questions to me, not the end client". She signs off with "M." and uses one exclamation mark a week, at most.
- **What she cares about:** reliability, turnaround, consistent terminology. A job delivered on the day she was told, with the glossary followed, is the best compliment she knows how to give back.

### Sample messages (proposal)
> **Mon 9:12 · Marit:** New one from the medical devices client — 4,800 words, user guide update, due Thursday EOD. Glossary attached, same as last time. Can you take it? M.

> **Fri 16:40 · Marit:** Got the delivery, thanks. Client already asked if "you" will do the next one too. Invoice in, they pay on the usual schedule. M.

> **(late payment) · Marit:** Heads up — accounting tells me the transfer for the user guide slipped. New date's in the system. Sorry, that one's on us, not you. M.

### Habits, inside the frozen numbers
- **When:** almost every week (90%), early in the week. The frozen rule is Monday ± 1 day, kept to weekdays, so in practice it's Monday about two weeks in three and Tuesday otherwise. *Learnable:* the first two weeks show the rhythm, and Marit's messages open with "New one…" every time.
- **Sizes:** mostly medium (a few days of work), now and then a small top-up or a large manual. *Learnable:* her brief states the size in her first line, and the planner's list shows it in hours.
- **Payment:** fast for an agency, 5 days after delivery, and she says so ("usual schedule"). When a payment is late (the shared 20%), **Marit tells him before he has to ask**: the message arrives on the day the money was expected, with the new date. *Proposal:* this is how the player learns that A is trustworthy even when the money isn't on time. It changes no number: the money app already shows the late payment; Marit's message is the story around it.
- **Missed deadline (frozen: −20% on the job, 14 days of fewer and lower-paid offers):** Marit doesn't scold. She writes one line ("Client noticed. Let's talk about capacity before the next one.") and then her Monday messages get rarer and shorter for two weeks. *Learnable:* the cool-down has a visible shape (her tone, gaps in the Mondays) and a visible end: after 14 days a "New one…" arrives as before.
- **Declined habit job (no mechanical cost):** "No problem, I'll ask around. M." Nothing else changes. *Proposal:* if he declines three A jobs in a row, Marit asks once, kindly, whether he's okay or just busy: story state only, no fewer offers.

### Story beats (existing), as scenes
**The week-2 story job (day 8).** Monday morning, Marit calls instead of writing, which she never does (a call in working hours counts as an interruption by its length, so its time comes from the share of work time the simulation already reserves for interruptions). It's a big one for her biggest client: 9,000 words, a deadline by the normal formula, and she's honest about the catch: the end client pays on its own long cycle, so the money lands on **day 33**, not in 5 days. She doesn't pressure him; she says she asked him first because she trusts him with it. The scene's choice is the frozen one: take it (the squeeze of weeks 2–4) or decline (allowed; A's offers halve for the rest of the run). If he declines, Marit is gracious ("Understood. I'll keep you in mind.") and the halving shows through fewer Mondays, never through a punishment scene. Day 33 goes on his calendar as one of the story-sized payments, so the long wait is visible from the start.

**The switch to post-editing (a day drawn in 8–21).** A short message on an ordinary day: the agency's big clients now send most text pre-translated, and Marit's jobs will be post-editing from now on ("Same glossaries, more words, different rate. I'd rather keep you on these than not."). She isn't apologetic and isn't excited; it's the weather, and she is telling him early because she respects him. In the planner, A's jobs now carry a post-editing tag (more words per hour, less per word, lower hourly). In the journal's objective part it's one line; his own review can say what it means to him (the +5 L). *Proposal:* the scene never blames a tool or a person. If the player asks Marit what she thinks, she says something true and small: someone still has to know when the sentence is wrong.

### Further story commissions (proposals)
1. **The same client again (replaces an A habit job, no economy change).** If he delivered the week-2 job on time, the next A habit job that comes up as *medium* after day 21 is written as a follow-up for the same end client ("they asked for you by name"). It is the habit job: same day, same chance, same size and kind (post-editing if the switch has happened), same pay. Only the brief and Marit's line change. A callback from the story job, earned by being reliable.
2. **The day-33 message (story only).** On the day the story-job payment lands, Marit writes: "It finally came through. Thanks for waiting on this one with me. M." No money beyond the frozen payment; a small beat on a day that's already full (rent was day 31, her deadline was day 32).

---

## B — the direct client

### Who they are
- **The client:** a small family business that sells abroad, run by **Teodor**, who writes most of the texts himself: product descriptions, a monthly newsletter, the odd letter to a supplier. Placeholder business: *a small tea-and-ceramics shop with an online store.*
- **Contact: Teodor**, the owner. Warm, curious, a little chaotic. He found the character through a friend of a friend and has stayed because, in his words, "the translated version still sounds like me."
- **Voice:** long, friendly messages with too many exclamation marks, a story before the request, and the attachment sometimes forgotten in the first message. Briefs are his own text with notes in the margin ("this joke is important!!").
- **What he cares about:** sounding like himself. He doesn't know the word "localisation"; he knows when a sentence has lost his voice. Of the three clients, B is where the character's craft is most visible, in small jobs.

### Sample messages (proposal)
> **Thu 10:05 · Teodor:** Good morning!! The autumn newsletter is ready (I think). It's short this time, about 900 words, the part about my grandmother's teapot must stay funny please. No rush, Monday is fine? Attaching now…

> **Thu 10:07 · Teodor:** …now actually attaching.

> **(late payment) · Teodor:** I am so sorry, I paid the wrong invoice number and the bank sent it back. Fixed now, it should come in a few days. How is the little creature?

### Habits, inside the frozen numbers
- **When:** most weeks (80%), late in the week: Wednesday, Thursday or Friday, equally often (Thursday ± 1). *Learnable:* his messages arrive mid-morning in the second half of the week, and the jobs are always small enough to fit around other work.
- **Sizes:** always small (500–1,500 words, a few hours). *Learnable:* B never sends anything big; he's the client who keeps money moving between larger jobs.
- **Payment:** the fastest there is: 2–3 days after delivery, as a direct client. When a payment is late, it's because of **his own small mistakes** (the wrong reference, a holiday at the bank), and he apologizes at length. Proposal for the story around the shared 20%: Teodor's late payments come with an apology message on the expected day; the money app shows the new date as usual.
- **Missed deadline (frozen consequences):** Teodor is understanding in words ("Life happens! Don't worry!") and the frozen cool-down shows as fewer Thursdays for two weeks. *Proposal:* the first message after the cool-down mentions he "used a machine translation for the last one, and it didn't sound like me" — a quiet, true line about the weather and about why he hires a person, not a complaint about either.
- **Declined habit job (no mechanical cost):** "Of course! Next time!" and, often, a question about the creature. *Proposal:* B is the client who notices the character's life (he heard the creature on the day-1 call), which keeps the client world warm without touching her storyline.

### Story beat (existing), as a scene
**The day-1 job (the tutorial).** The first morning after the confession scene. Teodor's message arrives: he's heard the character moved and is so happy, and here's a small one to start: a 1,200-word page for his online store, due at the end of day 2. The tutorial uses this job to teach the planner (drag the job onto the day, see its hours, the busy-day line), net pay (the offer shows net, as on Normal), and delivery feedback: when it's delivered, Teodor replies within minutes, the invoice appears in the money app's "money owed" list with **day 4** as its date, and on day 4 the first money in the new city arrives. *Proposal:* while delivering, he can hear the creature in the background of a short call; Teodor asks about it, and that question becomes a running thread (story state only) for the rest of the run.

### Further story commissions (proposals)
1. **The personal one (replaces a B habit job, no economy change).** One B habit job in weeks 3–4 is written as personal rather than commercial: Teodor asks him to translate a short letter he's sending to a supplier who became a friend, or a toast for a family occasion abroad. Same day, same chance, same size (small), same pay. It's an expression job in miniature, and a chance to show (in a short choice of phrasing) what the character does that a machine doesn't.
2. **The postcard (story only).** If every B job was delivered on time, a postcard or a small parcel note arrives in week 6 with a photo from the shop (perhaps a cup with a small creature drawn on it, as a joke). No money, no item, no effect; a callback the ending's photo album can use.

---

## C — the slow publisher-side agency

### Who they are
- **The agency:** a small agency that works mostly for publishers: catalogues, rights material, educational and non-fiction books, the occasional reissue. Slow because publishing is slow: everything goes through an editor, a proofreader and an accounts department that pays in batches.
- **Contact: Ines**, editorial coordinator. Precise, formal, quietly funny once you know her. She has been patient with him (she waited for him to settle after the move before sending anything big), which is why her day-29 request is hard to refuse.
- **Voice:** full sentences, a greeting and a sign-off every time, briefs as attached PDFs with style sheets and a named editor. She apologizes for the payment schedule before anyone complains about it.
- **What she cares about:** getting it exactly right. Consistency across a whole book, names spelled the same on page 3 and page 300, an editor who doesn't have to fix anything.

### Sample messages (proposal)
> **Wed 11:30 · Ines:** Dear [name], I hope the move has settled. We have a non-fiction title for a regional publisher: about 12,000 words, a gardening history, style sheet attached. Deadline per the attached schedule. As always, our accounts department pays ten days after delivery; I apologize in advance. Best regards, Ines

> **(on delivery) · Ines:** Received with thanks. The editor's note says only "clean", which from her is high praise. Invoice logged. Ines

> **(late payment) · Ines:** I'm sorry to write with this: accounts missed this month's batch for your invoice. I've asked them to include it in the next run and will tell you the moment it's sent. Ines

### Habits, inside the frozen numbers
- **When:** about every other week (45% a week), on any weekday. C has no fixed day in the frozen numbers. *Learnable:* the rhythm, not the weekday: "Ines writes about twice a month, and when she does it's big." The player learns to keep room for a C job without being able to predict the day.
- **Sizes:** medium (70%) or large (30%), never small. *Learnable:* her messages always come with a schedule PDF; a C job means planning days ahead.
- **Payment:** 10 days after delivery (faster than other slow agencies' 14), always explained in advance. When a payment is late, **Ines writes first**, formally, with the reason (a missed batch). *Proposal:* the player learns that C's money is slow but predictable in its explanations, which matters for planning the day-31 rent.
- **Missed deadline (frozen consequences):** Ines writes one courteous, slightly cooler message ("The editor has adjusted the schedule.") and her next brief comes later than usual. *Learnable:* her tone and a gap; after 14 days, the usual "I hope you are well" returns.
- **Declined habit job (no mechanical cost):** "Thank you for letting me know promptly." That's all, and that's the point: she values a clear no. *Proposal:* declining early (the same day) gets a warmer line than letting the offer lapse, as story state.

### Story beat (existing), as a scene
**The urgent commission (day 29).** Monday of the convergence week, early. Ines writes, for once without the full greeting: a translator fell ill, a publisher's printing slot can't move, and she needs 6,000 words by the **end of day 32**. She is direct about the terms: rush work at a better rate (+25% over her usual), and paid within 5 days ("I have already spoken to accounts"), which lands the money before the day-40 lease decision. She also says the true thing: she's asking him because he has been reliable, and she will understand a no.
- *How it plays:* the planner shows the collision honestly: her deadline evening is the same day, and from day 30 the creature needs the vet and extra care. Players who saw week 5 coming (his savings thoughts in week 4, her crunch on the calendar) may have room; players who start the commission on day 29 can finish it before day 32.
- *If he accepts:* the commission is a rush job with its stress cost; delivering it on time brings a short, warm reply from Ines and the money within 5 days.
- *If he declines:* frozen consequences: C's offers stop for the rest of the run, and +4 L (a regular client lost). *Proposal:* Ines thanks him for being honest and wishes him well, without guilt. The loss is his own feeling, shown in his review, not something she makes him feel. The weight of the +4 L is that he liked working with her.

### Further story commissions (proposals)
1. **The reissue (replaces a C habit job, no economy change).** One C habit job that comes up as *large* is written as a reissue of an older book whose first translation was weak: Ines asks him to "make it read like a book this time". Same day, same chance, same size, same pay. It's paid work that feels close to his own project, which can lead to a journal thought about the difference between this and the book that's his (story state only).
2. **The publisher's note on his book (story only, an idea).** *Marked as an idea.* If he mentioned his own book in a reply to Ines (a topic he can bring up), then in week 6 she writes a two-line personal note: someone on the publisher's side remembered the author he's translating, and she'd like to read it "when it's finished, as a reader". No offer, no contract, no money, no deadline: an acknowledgement only. The book stays self-initiated and unpaid during the run. (If even this reads as a hint of a deal, drop it.)

---

## How the player learns the habits (proposal)

- **Their voice is the tell.** Each client writes in a recognisable way, so after a week or two a message's first line says who it is and roughly what's coming (Marit's "New one…", Teodor's mid-morning story, Ines's PDF).
- **The money app's history.** Each payment record carries the client's name, so the player can see that A pays in about 5 days, B in 2–3, C in 10, and that late payments are scattered across all three. This is information the app already holds.
- **Rhythm over certainty.** A is "Mondays", B is "Thursdays", C is "about twice a month, always big". The habit jobs are still random draws; the player learns odds, not a timetable.
- **Cool-downs are visible.** A missed deadline shows as a change in tone and a gap in that client's rhythm, with a clear return after 14 days.

## Would need a number change (not proposed for adoption; listed for Nancy)

- **C on a usual weekday** (e.g. "after the Tuesday editorial meeting", Wednesday ± 1). The frozen `usual_weekday` for C is "any weekday"; giving C a day would make its habit easier to learn.
- **Per-client lateness** (e.g. A never late, B late only through small mistakes but more often, C late only by batch). The frozen 20% late share and 3–7 days are the same for every client.
- **B occasionally sending a medium job** (e.g. a catalogue twice a year). B's sizes are frozen at small only.
- **Fixed deadlines per client** (e.g. B's jobs always due the next Monday). Deadlines follow the shared formula.
- **A declined habit job thinning that client's offers** (e.g. after three declines). In the frozen numbers, declining a habit job costs nothing.
- **An advance notice that changes the odds** (e.g. Marit's Sunday "for tomorrow" message only when a job really follows). A message that states a coming job ahead of time is information, not hours or money, but it lets players plan around a draw the simulated players couldn't see; whether that matters should be checked before it becomes a rule.

## Would need a sim check (adds hours or money)

- **A follow-up job on top of the habit jobs** (e.g. the week-2 end client sending a second job in week 4 in addition to A's habit job). Adds hours and money in the weeks where the squeeze is meant to be felt.
- **A referral from Teodor** (a friend's business becoming a fourth occasional client). Adds offers, and direct clients pay fastest, which moves the cash path.
- **A tip or a bonus** (e.g. Teodor paying extra for the personal job, or C paying a bonus for the urgent commission). Adds money, and the urgent commission's trade-off with savings is tuned (§3.8, §3.9).
- **Ines offering paid sample work connected to the book.** Not allowed as a proposal at all: the book stays self-initiated, with no contract and no payment during the run. Listed only so it's clear it was considered and excluded.

## Open questions for Nancy

1. Do the three placeholders (an agency PM, a small shop owner, a publishing coordinator) feel right, or should any client be a different kind of person?
2. Should B, the client who asks about the creature, ever cross into the rest of his life (e.g. meeting Teodor in person), or should clients stay on the phone and in email?
3. Is the publisher's note on his book (C, idea 2) welcome, or does any acknowledgement from the publishing side feel too close to a deal?
4. Should the "replaces a habit job" stories be fixed (always the same story in that slot) or drawn from a small pool per client, so a second run reads differently?
