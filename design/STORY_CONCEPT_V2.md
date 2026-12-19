# Paws & Paychecks — v2 concept (working notes)

> Status: decisions so far for the longer, story-driven version. The v1 documents (`GAME_DESIGN.md`, `TECH_SPEC.md` and the v1 `CLAUDE.md`) describe the submitted class-assignment version and are not in this repo. Economy numbers and the simulation spec live in `SIM_BASELINE.md`; the reasons behind decisions are in `DECISIONS.md`.

## Decided

- Made for human players only; the v1 anti-AI-agent requirements no longer apply.
- Narrative life sim + resource management + roguelike, **42 in-game days** (6 weeks).
- Leaning toward **one turn = one day**, with uneven pacing (quick workdays, longer days off, fully played story days, occasional montage skips).
- No instant-reaction gameplay; small interactions should express feeling rather than test skill.
- Bankruptcy is possible, but it doesn't end the run directly: it leads to the **parents' ending** if a loan from her isn't repaid in time (see "Endings").
- **Endings come from five goals:** keep the pet, a good relationship with her, the book finished, low or medium stress, and a good financial situation. The best ending needs all five; the other four without the book is still a good ending (see "Endings").
- The pet is an **invented creature**. It arrives very young and grows through stages during the game; its growth doesn't have to match any real animal.
- Not necessarily web-only.
- Tone: warm and honest, not complaining about the current state of the world.
- **The character is a freelance translator.**
- **AI is "the weather"** in the narrative: an ambient condition of the world that shapes the work (e.g. clients asking for post-editing), not an antagonist, a plot driver or an argument.
- **The partner is an engineer** (field deliberately unspecified), with a habit of trying to quantify things.
- **Relationship and pet state are never shown as numbers**, only through qualitative indicators (behavior, tone, scenes).
- **Stress has two layers:** short-term (exhaustion, late nights, deadlines, emotions) and long-term (the situation, relationships, expectations of the future). Too much short-term stress turns into long-term stress (see "Meters and visibility").
- **Events:** fixed important events, random events drawn by stage, callbacks (including from everyday moments), and choices that change depending on earlier choices (see "Event system").
- **Daily cycle:** a common-sense default day (work 9 am to 5–6 pm, then rest / entertainment / time together, 8 hours of sleep by default) that the player can rearrange freely; sleep can be cut short at a cost; interruptions happen during the working hours the player sets, and not all of them are bad or important; an **imperfect auto-arrangement** plans the day and the player adjusts it easily (see "Daily cycle").
- **Roguelike effects:** effects such as working-efficiency modifiers are chosen by the player from **randomly offered** options; chances to pick come from a **mix** of sources (see "Roguelike effects").
- **The financial system is designed first**, with time as the shared currency; stress, the relationship and the pet are coupled to it through time and efficiency rather than derived from money.
- **Payment timing is compressed to game time** (roughly 2–14 days after delivery, sometimes late), with **one realistic long delay as a fixed story event** landing in the convergence week. Feedback on finished work comes **at delivery** (client reply, reputation, a visible "money owed" list); cash comes later.
- **The book starts with progress already made** (the character has been translating it for months); what remains are the hard parts. Its size is set by the ending targets and varies only a little between runs; it pays **no advance** during the run.
- **Clients:** most are types; **three regular clients** have their own habits, slightly better terms, and fixed story commissions. A **fixed small job on day 1** opens the run, and the **week-2 story job** is a choice that is hard to refuse.
- **Why they live apart** (decided 2026-11-30): her lease, and she's still deciding whether to move in. Her doubts are her own, not his fault (see "Living situation").
- **Normal difficulty is designed first** (decided 2026-11-29); Gentle and Hard follow. On Normal, both stress layers are shown as **bars with short text descriptions**, taxes are shown as **net pay**, the early warning is a **text reminder**, the daily cycle's unit is **the hour**, and the simulation's **cost of cutting sleep** is the game rule (see "Daily cycle" and "Meters and visibility").
- **The daily loop** (decided 2026-11-30): a **drag-and-drop timeline** that snaps to half hours; fixed, resizable and minimum-length blocks; **time with her as a kind of event**; a short-sighted **auto-arrangement** with a "repeat yesterday" button; interruptions split by **time cost**; and **her messages** as a channel of their own, where long silence has a cost (see "Daily cycle" and "Her messages").
- **Seeing ahead and looking back** (decided 2026-12-15): a **money app** on his phone (cash, runway, money owed, spending that tells a story), a **personal calendar** of important days, **invitations** for time with her, and a **journal** with an end-of-day review. Every must-see item now has a home (see "Calendar, journal and the phone"). His personal messaging isn't only her; the landlord and the vet are mostly automatic (2026-12-18).
- **Story map** (decided 2026-12-18): a story view of every discrete event by stage, week and day, for construction, and a monitoring view of the same data (see "Story map").

## Premise

The player character has just moved to the partner's city, and money is tight because of the move. On the night they celebrate his move, the character sends an application to adopt the creature, partly because they really want it and partly because they're not quite sober. They don't expect to be approved. They are, and the creature arrives at their home.

### Living situation
- The partner (she) **does not live with the character** and commutes to her company's office every workday.
- **Why they live apart** (decided 2026-11-30): two reasons. The visible one is **her lease**, which is coming to an end; she is choosing between renewing it and moving in with him. The other she doesn't say directly: **she is still deciding.**
- **His apartment has room for two.** He thought about living with her before he moved and chose a place that fits two people. They already spend some weekends there, without her name on his lease; her own place is too small for two.
- **Her doubts are about her, not about anything he did wrong.** They are about meaning: the kind of life she would have and what she would give up, social expectations, his expectations, and her own expectations of herself. Risk management and financial forecasting are part of her thinking, but not the core: what can be quantified isn't what she's really worried about. Her habit of quantifying things meets a question that numbers can't settle, and whether her doubts show up as numbers in the game depends on how clearly she sees them herself.
- **Day 40, the lease decision, is her decision point** (see "42-day structure").
- **A reading to be aware of** (noted, not changed): some players may read his renting a larger place as pressure, or her not moving in at once as testing him. The story stays as written; it's worth keeping in mind when writing those scenes (e.g. he never pushes, and it's she who raises it on day 40).

### Opening scene
- The game opens with the character **confessing to the partner** that the adoption was half impulsive.
- She is amused but encouraging: over the past year she has seen the character reading about the creature and how to care for it, off and on.

## Narrative lines

Four entangled lines: **the pet's growth**, **the character's career**, **money**, and **her situation / the relationship**.

### Principles
- Every **major** event should touch **at least two lines** (e.g. a client pays late the same week as the first vet visit, and the obvious fix is borrowing from her). Ordinary-day events don't need to (see "Event system").
- Each line has its own arc; the turning points **converge in one week** (week 5). What the player protects that week shapes the ending most.
- Convergence also works the other way: a few days where everything lines up well, to remember fondly.
- She has a life that doesn't revolve around the character; support goes both ways.
- All four lines ask the same question from different angles: can you live and express yourself in your own way?

### 42-day structure (draft)

| | Week 1 (days 1–7): Arrival | Weeks 2–3 (days 8–21): Growing | Week 4 (days 22–28): Pressure builds | Week 5 (days 29–35): Convergence | Week 6 (days 36–42): Resolution |
|---|---|---|---|---|---|
| **Pet** | Baby, settling in | Habits emerge; first growth stage around day 14 | Signs of the next change | Transformation or illness | Adult personality shows; inspection on day 42 |
| **Career** | Small jobs; returning to the unfinished book | A regular client moves to post-editing; a large agency job taken | Workload vs. book time | A big standard job vs. a book milestone | Book finished, or not |
| **Money** | Savings runway after the move | Payments start flowing | Getting tight | Monthly rent (around day 31) + vet bill + the long-delayed payment from week 2 | Stable, in debt, or broke |
| **Her** | Normal work rhythm | Her big project ramps up | Her crunch begins | Her deadline + her crossroads | Her decision; the lease / moving-in decision |

- End of week 3 (around day 21): a good day where lines align, as a breather before the pressure.
- Monthly rent is paid from moving savings on day 1 and falls due again inside the convergence week.
- **Week 5's fixed pressure** (besides rent, the vet booster and the late story-job payment): an **urgent commission** from Ines, the regular client in publishing: a sample due for a book fair (hard to refuse; refusing loses that client), the **creature's illness** (a vet visit, extra care, a broken night), and **her deadline evening** on **day 32, the same day the commission is due**, when she asks him to be there. Together they overflow even a careful schedule; players who plan ahead can finish the commission early.
- **Day 33:** both deadlines are done, the story-job payment arrives, and a quiet evening together brings some relief.
- **Day 26:** a rent reminder (the landlord's note, or her asking), so the day-31 rent doesn't come as a surprise.
- **Week 6, the lease decision (day 40):** her lease is ending, and she suggests moving in together. She would move into his apartment, which already has room for two. It takes about $1,000, described as **the savings they set aside for living together** (a cushion for the unexpected), not a deposit or moving costs; so it needs savings and a good relationship. Moving in gives the ending a "moved in together" variant; otherwise, they'll wait.

## Daily cycle

- **Default workday:** working hours 9 am to 5 or 6 pm; the time after is for rest, entertainment or time together (accompaniment); **8 hours of sleep by default**. The default should match common sense.
- **Free arrangement:** as a freelancer, the player can rearrange the day, e.g. go out in the afternoon and work in the evening.
- **Time unit: the hour** (decided 2026-11-29); the planner snaps to half hours (decided 2026-11-30).
- **Sleep can be cut into**, with a cost: the simulation's rule is the game rule (+4 short-term stress per hour cut, +3 more for each consecutive short night, −5% efficiency the next day per hour cut), unless the full systems design shows a problem.
- **Interruptions** happen during the working hours the player has arranged. **Not all of them are bad or important**: some are pleasant, some neutral, some matter.
- **Auto-arrangement:** the game proposes the day's plan (when to work and which project to work on), which the player can adjust easily. It is **deliberately imperfect**, so that the player always has something to work on and decide.

### The planner (decided 2026-11-30)
- **A drag-and-drop timeline of the day**, like a calendar's day view. Beside it, a list of what's possible today: each job with its remaining hours and deadline, the book with what's left, time with her when she's free, and the creature's care need. The player drags activities onto the day; the day's shape shows how much each takes up.
- **Snaps to half hours**; the hour is the display unit.
- **Three kinds of block:**
  - **Fixed length:** e.g. the vet visit, the long walk, brunch, a class. Drag only.
  - **Resizable:** paid work (one block per job), the book, leisure. Drag and stretch freely.
  - **Resizable with a minimum:** the creature's care (the day's need, which can be split), sleep (no less than 4 hours). A marker shows where the block starts to count.
- **Time with her is a kind of event**, not one block. Specific plans (a dinner out, cooking together, a film) have their own fixed length; **open time together** is resizable with a 2-hour minimum: she decides what they do, and it ends at the next block. All the with-her time in an evening adds up and counts once it reaches 2 hours (4 hours for a weekend half-day), so most specific plans should be 2 hours or more, or pair naturally with open time.
- **A summary under the day:** hours per kind (paid, care, her, book, sleep, free) and the **13-hour busy-day line**.
- **The auto-arrangement is short-sighted, not wrong.** It places the essentials first (the creature's care, fixed events, her deadline evening, time with her when she's free); plans **only today** (it doesn't see rent, her crunch or the week-5 overflow coming); does paid work in **deadline order**; gives the **book only leftover time**; **never cuts sleep or extends working hours** (it says what won't fit instead); and **fills the rest of the day with leisure**. Its blind spots are learnable, so planning ahead, overwork and protecting the book stay the player's decisions.
- **"Repeat yesterday"** copies the previous day's plan as a starting point.
- Later UI detail: a tap-and-step alternative to dragging, for touch screens and players who find dragging hard.

### Interruptions (decided 2026-11-30)
- **Split by time cost.** Any interruption can offer a choice; what differs is the time it takes.
  - **Under 30 minutes** (shorter than the planner's step): not scheduled, and it changes **story state only** (a bond, a callback, how someone talks to him), never time, money or stress. Example: the creature knocks over a cup. He can try to teach it not to; it won't work, and it will do it again, but it likes him for trying.
  - **30 minutes or more:** takes its time from the 0–25% of work time the simulation already reserves, so choices decide *how* that time is lost and what it plants, not whether more time is lost.
- **How minute-level interruptions appear** depends on their function (and the art available). **Most are a small card** the player can act on or let pass while the day goes on. One **pauses the day** when it happens for the first time, is interesting, and involves the creature, so first moments with it get a beat of their own.
  - Detail to settle when building: whether "first time" means the first time in this run or the first time ever (across runs). Counting across runs would let returning players skip pauses they've already seen.

## Her messages (decided 2026-11-30)

- **A channel of their own, not interruptions.** Her messages arrive through the day (her commute, her lunch break, late at night in her crunch weeks) and wait with an unread marker. The day doesn't stop.
- **The character chooses what to share and how to reply.** Through her messages the player should feel she is someone with her own life and character.
- **Replying takes minutes:** it isn't scheduled and changes story state only (her tone, what she shares next, callbacks). A call during his working hours counts as an interruption by its length.
- **What messages carry:** her own life and work; her crunch weeks, announced in advance (a must-see item, told in her voice); half-said hints of her doubts about moving in, as she sees them more clearly; and her invitations, which become fixed blocks in the planner.
- **Late replies are fine, silence isn't.** A late or short reply ("busy, talk later") is understandable. But silence makes people worry, or feel they don't matter:
  - after **about 3 days with no reply at all**, she calls to check that he's okay (care, not blame);
  - a **second silent stretch** in the same run leads to a conversation between them, and **the next evening with her is tense** (the existing rule: it counts half, adds stress, and blocks "she notices" for a few days).
  - Recorded, not applied: a harsher consequence, the week counting as missed with her, in case playtesting shows the tense evening is too light.
- These rules don't touch the frozen economy: the simulated players never went silent, so a player who replies, even briefly, is never affected.

### Topics (direction to prototype, 2026-12-16)
- **Quick replies stay the default**, so ordinary days stay light.
- **Topics:** beside the quick replies, the player can mention topics gathered from his day (the creature knocked over a cup) and from what she said (her presentation on Wednesday). Choosing what to say is his craft as a translator.
- **Actions on topics:** some actions can be used on a topic, e.g. inviting her to meet about something she mentioned (a film she wants to see).
- **Remembering and forgetting:** topics fade after a few days. If he picks up what she mentioned while it's fresh, he remembers; if not, it's gone. No reminder system is needed, which keeps remembering meaningful.
- **Promises:** telling her in advance that he can't make something is part of the same system, and gets a softer reaction than not showing up. Fixed events keep their time rule (a missed evening still counts as missed).
- **No separate tone choice:** his stress and the relationship set the tone of what he writes.
- **Her reactions** are written by kind of topic and context, plus specially written ones for the moments in her arc; consequences stay story-only.
- **Try before committing:** a rough text prototype of one week of messages, to see whether it feels like care or like a puzzle, and how much writing it really takes.

## Calendar, journal and the phone (decided 2026-12-15)

### The money app
- An app on his phone, next to her messages: **cash, the runway** (days of costs left) and **money owed** with expected dates.
- **Spending tells a story:** records are itemized and specific ("the creature chewed the charger, $35"), and they add up to the frozen totals. The random small costs that already exist ($20–150, about one every four days) become these stories; shop items, vet bills and rent are itemized already. The records only describe: they don't add new spending choices.
- **Living costs are weekly purchases** (decided 2026-12-17): small purchases on weekdays, a weekly grocery run on Saturday or Sunday, household items on the weekend, and one share of the monthly bills each Thursday, so every week costs the same $336 (the frozen $48 a day). This is schedule A from the simulator check (`sim/reports/LIVING_COSTS_CHECK.md`): it changes no ending beyond noise. Putting all the monthly bills on one day was not safe.
- **The runway is shown at the daily average** (cash ÷ $50 a day), not by walking through the coming purchases, so a bill a few days away doesn't make the runway jump.
- Idea for later: going grocery shopping with her on the weekend.
- A **savings goal** can appear here from week 4 (see "His savings thoughts").

### The calendar
- **Personal, not a schedule:** only important days, each with a mark and a short line, and only once he knows about them. Rent is there from day 1; her crunch appears once she mentions it; the week-5 illness never appears in advance.
- **Expected payments live in the money app;** only story-sized ones (the week-2 job paid on day 33) go on the calendar.
- **No player reminders or planning feature for now** (decided 2026-12-16). The plans a good ending needs are few and large, and the calendar already holds their anchors (rent, day 32, day 40). The first playtest checks whether players forget things, especially in week 5. Small, personal things (what she mentions, promises he makes) are handled through topics in her messages instead (see "Topics").

### Time with her
- Comes from **invitations, hers and his**, as it would in life. There must be enough each week to meet the relationship need, including her crunch weeks with only 2 free evenings, so a player who accepts never misses a week for lack of chances.

### The journal and the end-of-day review
- Each day ends with a journal entry: **an objective description** of what happened, then **his own review**.
- **His review is skipped when stress is too high** (and in some other situations). A missing review is itself a sign of stress.
- **The warning sign and the care record** (time with her, tense evenings, the creature's care) **always appear in the objective part**, so they never disappear when they're needed most.
- Over 42 days, the journal becomes a record of how the player lived, which the ending can draw on alongside the finished book and the creature's personality.

### His savings thoughts
- Savings come up as **side thoughts** during the run, and **at least once, clearly, in week 4** (before day 29) he thinks seriously about life afterwards and about saving. Client C's urgent commission on day 29 is a trade-off with savings for moving in, so the player must know savings matter before it arrives.

### His personal messaging (decided 2026-12-18)
- **Not only her:** a phone where she is the only contact would feel strange, and every message would give away that it's her.
- **The landlord and the vet are mostly automatic** (the day-26 rent note, vet reminders). Whether the vet has exceptions is decided when the specific plot is planned and written.
- Other contacts are still proposals (see "Open questions").

### Her spreadsheet
- Shows **levels of his state** that can be read at a glance, unlike the descriptive journal. It matters most on Hard, where stress is only body language. If it ever shows the relationship or the creature as levels, that's a deliberate exception to "never numbers": her quantifying lens, earned through an evening with her.

## Roguelike effects

- Effects modify the character's play, e.g. **working-efficiency effects**: "doing only one thing in a day boosts efficiency", or "doing at least two things in a day improves it".
- They are part of the roguelike layer: **the options offered are random**, and the player chooses among them.
- Chances to pick come from a **mix**: guaranteed weekly picks, picks earned through play, and effects that can be bought. Expected counts and sizing are in `SIM_BASELINE.md` §8.

## Her career

- **She is an engineer.** The specific field is left unspecified on purpose.
- Her defining habit: **she tries to quantify things**, including things that may not be measurable.
- Office-based, with real deadlines and an arc of her own.
- Her crossroads: **a promotion**, or **going independent**.
- Must **not** be in direct conflict with AI, or affected by AI the way the character is.
- She should show that meaning can exist inside structured, stable work, which also balances the character's "expression vs. standard results" theme: some work matters precisely because it has to be done exactly right.
- (Earlier candidates considered: exhibition designer / curator, architect, urban planner.)

## Themes

### Expression vs. standard results
- AI can replace work that only needs **standard results** ("industrial needs"), but not **self-expression**: in expression, *how* something is said matters as much as what is said.
- AI can help a person achieve what they wanted but couldn't do alone, but their own ideas, decisions and concepts should still be clearly visible and have their own style.
- The game doesn't need to make an argument about AI (AI is the weather). What it should carry are universal feelings: **expressing what we want to say in our own way, the contentment of creating something we like, and spending time with things and people we enjoy.**

### How this could show up (ideas, not decided)
- Translation sits on this line: some jobs only need a correct, standard result (e.g. post-editing), while translating a book is expression; two translators produce two different books.
- The character's daily tension can be *which kind of work am I doing today, and how much of myself goes into it*, managed like money and time, not taught as a lesson.
- The player's phrasing choices in the book project could build up and appear in the finished book at the end, alongside the photo album and the creature's personality, as evidence of how the player chose to live.
- The same idea applies to caring for the creature and the relationship: there's no "correct" standard result; the *how* is the point.

### Requirement
- The game should explain, somewhere in the story, **why the character chose translation, what they wanted to do, and what their own project means to them.**

## The character's own book project

- **Self-initiated** (decided 2026-11-27): no contract and not a commissioned job. If the book is finished, it gets paid **after the game ends**, so the payment never affects money during the run.
- **Starts with progress already made:** the character has been translating it in spare time for months, since before the move. The existing pages anchor the character's voice and partly explain why they chose translation without stating it.
- **What remains are the hard parts:** the chapters the character kept putting off. This justifies a slower, more careful pace (choosing words and phrases) and gives the in-game work emotional weight. Starting progress and which chapters remain can vary per run.
- **Time budget:** finishing should be a real sacrifice, but doable. Its size is tuned so that a balanced (careful) player finishes in about 40–50% of runs; the starting progress varies only a little between runs, so finishing depends on choices, not dice.
- **Near-finished:** if the last part is at least half done, the ending can say the book was finished a month later. That counts toward the good ending, not the best one.
- **No advance:** the book pays nothing during the run (an advance made book-focused play almost risk-free in the simulation).
- Its milestones mainly help **stress relief and emotional state**, not money, because that's closer to reality. Only a few effects (e.g. deep focus, old margin notes, reading aloud) change how fast the book goes. Working on it is a choice that costs time and paid work but restores the character.

### Reading aloud to the creature ⭐ (keep this)
- The character tries out translated passages by **reading them aloud to the creature**.
- The creature reacts to the *sound* rather than the meaning; it becomes the book's first audience.
- A small, private ritual that shows the character's voice without explanation.

### Other ways to reveal the backstory (ideas, not decided)
- The worn original copy of the book on the desk, with the character's old margin notes.
- The partner asking about the parts of the story she doesn't know; the player can open up or deflect.
- The finished book's dedication page at the end, depending on how the run went.

## Work and clients (decided 2026-12-17)

### The work app
- **All paid work lives in one app.** Offers appear as **cards**: the client, the size, the net pay, the deadline, the payment terms, and when the offer expires.
- **The inbox separates one-off offers from the regular clients.** Each regular client has a thread with their messages and their job invitations (also cards), in their own voice. Her messages stay in his personal messaging, so work stays apart from his life.
- An accepted job goes to the planner's list; a delivered job's invoice goes to the money app's "money owed".

### Where one-off work comes from
- **As it does in the industry,** and impersonal: offers from agencies he's registered with (an agency name, a project manager who changes), job-board notifications, and short notes from strangers who were recommended to him.
- **Offers last a day** (the frozen economy). There is no first-to-click race, since the game has no instant-reaction gameplay; an offer left too long can be "taken by another translator", as story.

### Client C: publishing
- Publishers commission book translations directly and as long projects, so a publisher is unlikely to be a regular client. But publishing has regular short paid work around books: **sample translations, synopses and reader's reports**.
- **Ines** works in a literary agency's **rights department** (decided 2026-12-18) and sends that work: irregular, to deadlines, paid slowly (C's frozen numbers are unchanged). Her habit jobs are mostly samples and synopses, counted in words; reader's reports come mainly through pool stories.
- **Day 29's urgent commission** is a sample due for a book fair, an immovable deadline.
- **She is the person closest to his own book.** Translators pitch books with a synopsis and a sample, so she might read his after the run, never as a deal during it.
- **News from publishing:** knowing the book he's translating, she passes on things she hears, e.g. whether a cultural institute is looking for new books or translators. Any opportunity points **beyond the run** ("the next round opens in spring"), so the book never feels required; the ending can pick it up (whether he applies, or sends her a sample once the book is done).

### Client B: Teodor, a friend at a distance
- They live in different cities and never meet, but over the run **Teodor becomes a friend**. At some point he starts writing outside work (a photo of the shop's new cups, with the creature drawn on one), which marks the moment. Story-only: a friendship of his own, outside her storyline.
- **The moment** comes after three delivered B jobs, so anyone who keeps working with him reaches it; answering his questions about the creature may bring it a little sooner (decided 2026-12-18).

### Stories that differ each run
- **The fixed story beats stay fixed:** the day-1 job, the week-2 story job, the switch to post-editing, the urgent commission. They carry the structure and the balance.
- **The stories that replace habit jobs** come from a small pool per client (about three or four each), preferring ones the player hasn't seen in earlier runs, so a second run reads differently. As a starting point: **2 stories for A, 2 for B, 1 for C** per run, a story seen in earlier runs weighted at about a quarter (decided 2026-12-18; adjust after playtesting).
- **"Taken by another translator"** is fine as an occasional label on expired one-off cards; there is no race, since every offer lasts a whole day.

### Every regular job tells part of a life (decided 2026-12-18)
- The work cards are random draws, and each job from a regular client is also a window into that client's life, so **no regular job is plain**.
- How, to be settled when the clients' stories are written: an **arc per client**, told through their jobs or, when no job comes in time, through messages (Ines sends only a few jobs a run); the **pool stories** for variety between runs; and **a line of their life** on the other jobs, often in the text itself (the product page for Teodor's new cups, a sample from the book Ines champions).
- Story-only: the habit jobs are drawn as frozen, and the story is attached afterwards.

## Core money mechanic

- The character is a **freelance translator**: they can stay home and care for the creature, but they have to choose which jobs to take.
- There's no regular salary. Payment arrives **after a job is finished**, and sometimes **late**.
- **Payment timing is compressed to game time:** direct clients pay within a few days, standard agencies in about a week, slow agencies in about two weeks; some payments run late. One large agency job taken in week 2 is paid only in week 5, as a fixed story event.
- **Clients:** most clients are types (direct, standard agency, slow agency). **Three regular clients** are special: slightly better pay or faster payment, their own habits (e.g. usually sends something on Mondays), reputation that counts more, and one or two **fixed story commissions** on set days. Their other work arrives randomly but follows their habit, so players can learn and plan around it.
- **Day 1:** a fixed small job from the regular direct client opens the run and doubles as the tutorial; it pays around day 4.
- **The week-2 story job** comes from the regular agency and is a choice that is hard to refuse; declining is allowed but hurts that client relationship.
- **Rush jobs** pay more but have short deadlines and a higher stress cost.
- **Taxes** are a fixed 22% of payments, shown as **net pay** on Normal (decided 2026-11-29): the player never has to do the arithmetic, and it matches how the simulation applied tax.
- **Feedback comes at delivery:** the client's reply, a reputation change, and the invoice appearing in a visible "money owed" list with its expected date. Cash comes later.
- The player has to manage how long each job is expected to take against when bills are due.
- Small paid jobs (hours to a few days) keep money moving; the character's own book project mostly doesn't pay (see above).

## Endings

### The five goals
1. **Keep the pet** (the creature is well cared for).
2. **A good relationship with her** (not ignoring her too much; any loan from her repaid on time).
3. **The book finished.**
4. **Low or medium stress.**
5. **A good financial situation:** not in the parents' ending, no debt left, and about two weeks of living costs as a cushion. "Okay" = no debt but less cushion. "Poor" = still owing her (or late rent) when the game ends. Savings beyond the cushion can become their **savings for living together** when they move in (a variant of the best and good endings).

### Tiers
- **Best:** all five goals.
- **Good:** goals 1, 2, 4 and 5 without the book (a near-finished book can be "finished a month later").
- **Mixed / hard:** fewer goals met; which goals are missed shapes the ending's story.
- **The parents' ending:** borrowing from her stings at once and keeps weighing on the character until it's repaid. If the loan comes due during the run (7 days on Normal; 5 on Hard) and isn't repaid, the character's parents call and help, and the run ends. It is warm, not a punishment.
- **A loan still open when the game ends** (borrowed in the last days) doesn't trigger the parents' ending; the ending acknowledges that the character still owes her.

### Targets
- A balanced player should reach the best ending in roughly 35–45% of runs, and a good ending or better in most runs.
- A player who commits to the book finishes it and reaches the best ending more often, but risks the parents' ending or ending in debt.
- Exact targets per strategy are in `SIM_BASELINE.md` §9.

## Meters and visibility

- **Relationship** and **pet** (mood, health, growth): never numbers. Shown through behavior, her messages and tone, scenes, and similar qualitative indicators.
- **Money:** exact (bankruptcy has to be plannable).
- **Stress** has two layers, and total stress is their sum:
  - **Short-term stress:** exhaustion, staying up late, deadlines, temporary emotions (e.g. the sting of asking her for money). It rises and falls quickly; sleep, rest, time with her, the book and most events reduce it.
  - **Long-term stress:** the character's situation: money and debt, the relationship, the creature's health, the career ("the weather"), and expectations of the future. It changes slowly and falls mainly when its causes are resolved: a payment arriving, rent paid, the loan repaid, a good week with her, and **book milestones** (the book is about the character's future and own voice).
  - **Conversion:** short-term stress that goes beyond a set level on a day, or stays high for several days, turns into long-term stress. A crunch that goes too far leaves a mark rest alone can't remove.
  - **Stress strains relationships:** when the character is very stressed, evenings with her can turn tense (short replies, a small argument) and count for less, and the creature gets unsettled and needs more care. People under stress don't get on with others as well.
  - **Week 5 is stressful for everyone,** and the stress built up there carries into the ending (through long-term stress, her and the creature).
  - **The stress arc:** he starts with real long-term stress (just moved, tight money, a new creature, unsure about all of it). **Ordinary good things don't bring it below that level before the end of week 5**: a payment, a calm day or a nice week with her keep it from growing, but his situation doesn't really get easier than the day he arrived. **Real accomplishments are felt**: a book milestone, the good day around day 21, or support can bring it lower for a while, before the situation reasserts itself. Problems push it higher, and week 5 adds the most. Week 6 is when it can finally resolve.
  - **Overwork and the way back** (decided 2026-12-16): no new mechanic. A player who changes course already recovers; short-term stress falls fast, long-term stress takes a week or two of calmer days. The existing **illness day** (after 2 days of very high stress, a chance each day that he can't work) is presented as **his body forcing a stop**, with a journal scene as a turning point, and the journal makes the way back readable: what helped, and that the long-term part takes time. The weeks at maximum stress belong to a player who never rests.
  - **Warning and support:** a warning sign shows when long-term stress is rising fast (not at a fixed level), so planning ahead is the main defense. On Normal it's a **text reminder** that he doesn't feel so well right now (or similar); the wording is a writing task. Support is earned: once per run she notices and makes him stop (dinner, an evening together), and once the creature curls up next to him while he works. Each happens only if he looked after them consistently (she needs no missed week with him in the last three and no recent tense evening; the creature needs almost no neglect), and never in the first two weeks. Her support should matter a lot in week 5, but a careful player can sometimes get through without it. (A "held together" period, where she helps him hold together for a few days, was tested and not adopted.)
  - **Shown on Normal** (decided 2026-11-30): short-term and long-term stress are each a **bar with a short text description** (e.g. "tired", "worn down"), not exact numbers. Players can plan without optimizing exact values, and a long-term bar resting at its floor for weeks reads as a state rather than a stuck number. How visible stress is on Gentle and Hard is still open.

### What the player must be able to see

The economy only balances if the player can see these coming (from the simulation's freeze summary). Where each lives (decided 2026-12-15):
- the bill calendar, above all the day-31 rent (with the day-26 reminder) → **the calendar**;
- the cash runway (how many days of costs are left) → **the money app**;
- the money-owed list: who owes what, and when it should arrive → **the money app**;
- her crunch weeks, announced in advance → **her messages**, then **the calendar**;
- the warning sign when long-term stress rises fast → **the journal's objective part**;
- a day's planned hours, and when a plan tips into a "busy day" → **the planner's summary**;
- how the relationship and the creature's care have been going: missed weeks, tense evenings, neglected days (they decide whether support is earned, so without this record support would feel random) → **the journal's objective part**;
- how much of the book is left → **the planner's list**;
- what moving in together will cost, so it can be planned from week 5 → **his savings moment in week 4** and **the money app's goal**;
- unread messages from her, since a long silence has a cost → **the phone**.

### Playtesting notes
- The tuned stress reliefs for good moments are small. If accomplishments (a book milestone, the good day) feel weak in play, strengthen how they're presented (the scene, music, the creature's reaction) before changing the numbers.
- Playtest the book's pacing, the first month's cash and the rent first: they're the most sensitive numbers.

## Event system

- **Fixed important events:** story beats on set days (e.g. the opening confession, the day-1 job, growth stages, the week-2 story job, rent day, the long-delayed payment, the convergence week, day 42).
- **Random events by stage:** drawn from pools tied to the stage the player is in.
- **Callbacks:** some choices schedule later events (e.g. a promise made now comes due days later). **Everyday moments can plant callbacks too**, as in real life (e.g. a neighbor chatted with early on turns out to matter later).
- **Choices that depend on history:** the options offered in an event can change according to choices the player has already made.
- **Ordinary-day events** don't need to touch two storylines. Their job is **immersion** (the texture of daily life with the creature, the city, her) and **small relief**, such as a little stress recovery.
- **Events dress the simulation's rolls** (decided 2026-12-16): interruptions, the bad interruption, random small costs, late payments and the illness get their stories from events; anything beyond them is story-only, so the economy stays frozen however many events are written.
- **State-triggered events** are allowed but story-only (low savings: he opens the money app twice; high stress: the creature hides). The existing state-triggered mechanics (support, the warning sign, tense evenings, the silence call) keep their rules.
- **Stages** are the five phases of the 42-day structure (Arrival, Growing, Pressure builds, Convergence, Resolution). The creature's growth stage and her arc are tags.
- **Tags:** storyline, phase, kind (ordinary, major, callback), when it can happen (working hours or evening), time cost (minutes, or 30 minutes and up), conditions on state, once-only or repeatable.
- **Weights:** a base weight, adjusted by conditions, a penalty for anything seen recently, and a guarantee that each storyline appears every week. Callbacks are dated events scheduled by earlier choices.

## Story map (decided 2026-12-18)

A tool for story construction. Most of the game's narrative is **discrete**, in different forms (her messages, calls, scenes, job cards, journal lines, calendar entries, notifications), and spread everywhere, so the overall structure is hard to see without it.
- **Story view (for construction):** every specific event, by stage, week and day, in lanes for each storyline (the creature, her, his book, each regular client, money and home, other people). E.g. a daily-sharing message from her that could arrive in a stage, or something someone will definitely tell him on a set day. It shows what is fixed and what is possible, in what form, and from whom, so the structure can be checked as a whole.
- **Monitoring view (for the process):** the same data seen as likelihoods: how often each event appears across many runs, on which days, and where days get crowded or beats never appear.

## Open questions

- His other contacts (proposals): people from home (a family group chat or an old friend), Teodor writing in personal messaging once the friendship begins, a translators' group chat. Anyone besides her who invites him somewhere would compete for his evenings and needs a sim check; until then, other people talk but don't invite.
- The story map: the event data format it reads (shared with the game), and who builds it.
- Gentle and Hard: their presets, and how visible stress is on each (Normal shows both layers as bars with text).
- How taxes are shown on Gentle and Hard, if different from Normal's net pay.
- Whether topics in her messages work (see "Topics"): to be tried with a one-week text prototype.
- Platform/engine, and the writing tool (ink, Yarn Spinner or plain files).

(Effect sizes, offer rates and starting cash were set by the simulation and are frozen after round 8; see `SIM_BASELINE.md`.)