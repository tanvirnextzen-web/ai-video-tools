# SERIES-BIBLE.md: how to write a পুচুর উল্টা বুঝ episode that people watch to the end

For the AI agent that writes the daily story. Read this once per run, before writing the story file.
[README.md](README.md) covers the file format, [EPISODES.md](EPISODES.md) is the log of what has
been made, and [AGENT.md](../../AGENT.md) covers the rest of the job.

The characters' personalities and relations below were agreed with Tanvir on 2026-12-30; change
them only with his OK. Their looks are locked and are never changed.

## 1. The show in one line

পুচু, a cat in শিমুলপাড়া, hears a Bangla idiom (বাগধারা) and takes it word for word. Everyone gets
pulled into the mess, and at the end someone gives the real meaning in one easy line. It is comedy
first, and the lesson comes second.

## 2. Who watches (from the market research, section 9)

Facebook carries most of the viewing in Bangladesh. Its accounts are 13+, so small children mostly
watch on a parent's phone, with the parent next to them. A good episode therefore has something for
all three of these in every video:

| Viewer | What makes them laugh | What to put in |
|---|---|---|
| Children 4–9 | Pictures they get without words: falls, chases, faces, an animal doing a human thing | At least one big visual gag that works with the sound off |
| Children 10–15 | Being cleverer than পুচু: they know the idiom and see the mistake coming | The idiom said clearly early, so they can enjoy waiting for পুচু's mistake |
| Parents, grandparents | Everyday village life they know, an idiom from their own childhood, a grown-up's dry reaction | One line or reaction from Ma, Karim or Rahim that only a grown-up fully gets |

## 3. Language

- সহজ, everyday spoken Bangla. Standard spoken words, not one district's dialect, no hard
  literary words. English only where a Bangladeshi child would use it (বল, স্কুল).
- One line is at most about 12 words, and one thought.
- The idiom is said word for word exactly once in the setup, by a grown-up or Arif, in a normal
  sentence. পুচু repeats it as a question.
- The real meaning is given in under 10 simple words ("মানে খুব অবাক হওয়া").

## 4. The characters

Each one has a want and a flaw. Comedy comes from the flaw, not from insults.

| Character | Who | Wants | Flaw / comic job | How they talk |
|---|---|---|---|---|
| পুচু (cat) | The hero | To help, and to be right | Takes every idiom literally, and is very sure of it. Never mean, never stupid in other ways | Quick and excited, asks "মানে?" and "তাহলে…!" |
| আরিফ (boy, ~9) | পুচু's best friend | To play and get out of chores | Gives half explanations, so পুচু runs off before the meaning comes | Fast, friendly, often "আরে না, না!" |
| মা | Arif's mother | A calm house, food on time | Uses idioms all the time without noticing; strict but warm | Short orders, sudden laughter at the end |
| করিম চাচা | Runs the tea stall | Customers, gossip | Talks too much (মুখে খই ফোটে); his stall is often the victim | Long sentences, proverbs |
| রহিম দাদু | Arif's grandfather | Peace, and telling old stories | Slow, half deaf in a funny way; often the one who gives the meaning, with a joke | Slow, "আমাদের সময়ে…" |
| রাসেল (boy) | Arif's friend and rival | To win every game | Shows off, dares people; often caught by his own trick | Loud, boastful |
| মিতু (girl) | The neighbour girl | To find out the truth | The smart one: she sees পুচু's mistake first; sometimes she wins | Calm, a little teasing |
| ভুলু (dog) | The yard dog | Food, sleep, chasing | Cat-and-dog rivalry with পুচু; scared of small things | Few words, barks |
| মিনি (rabbit) | Mitu's rabbit | Carrots, a safe hiding place | Very fast and very shy; disappears at the wrong moment | Squeaks, a word or two |

Running jokes (bring each back now and then, not every episode): পুচু's "বুঝে গেছি!" just before
a wrong idea; ভুলু and পুচু both claiming the same spot; করিম's tea that nobody gets to drink;
দাদু mishearing a word.

## 5. The episode formula (50–55 s, 10–14 lines)

| Time | Part | What happens |
|---|---|---|
| 0–3 s | **Hook** | Start in the middle of something odd that reads with the sound off: পুচু doing something absurd, a fall, a chase. No logo, no title, no slow start |
| 3–10 s | **Setup** | Someone says the idiom naturally. পুচু: "<idiom>? বুঝে গেছি!" |
| 10–35 s | **Three tries** | পুচু acts it out literally three times, each bigger than the last (rule of three). Each try ends on a clear reaction face |
| 35–45 s | **Climax** | The biggest physical payoff (a fall, a run, a mess) and it lands on a grown-up |
| 45–52 s | **Meaning** | Someone gives the real meaning in one line, plus পুচু's last twist: a final joke that shows he still half misunderstands |
| 52–55 s | **Button** | A last reaction everyone shares (laugh, sigh), held for a beat |

Rules that keep people watching:
- Something must move or change on screen at least every 3 seconds.
- Every line gets a reaction from the listener (a face, a look, a point).
- No more than 4 people on screen in one episode; 2–3 is better on a phone.
- The last try (the climax) uses a whole-body beat (`[run]`, `[fall]`, `[walk]`), not only faces.

## 6. Every episode new

Before writing, read the last 10 rows of [EPISODES.md](EPISODES.md), then choose so that none of
these repeats the previous episode, and the idiom never repeats:

- **Idiom** from the bank (section 7) or a new one; check its meaning in a dictionary first.
- **Place**: rotate through the 13 places (README `place`), so the same place does not come twice in a row.
- **Time and weather**: vary `mood` and `weather`; let the idiom pick it where it fits (rain for ব্যাঙের ছাতা, night for হাতে চাঁদ).
- **Cast**: পুচু is in every episode, and Arif in most. Rotate the third and fourth character so
  everyone appears within any 5 episodes.
- **Who says the idiom** and **who gives the meaning**: change both each time.
- **Joke type**: rotate among a chase, a mix-up, a wrong object, a wrong place, and copying someone.

## 7. Idiom bank (check the meaning before use; strike out when used)

Each has a literal picture পুচু can act out. Ones marked * need a prop that may not exist yet
(`assets-library/sets/props.json`); without the prop, choose another idiom.

| Idiom | Real meaning | পুচু's literal idea |
|---|---|---|
| আকাশ থেকে পড়া | to be very surprised | waits under the sky with a mat to catch whoever falls |
| ঘোড়ার ডিম | nothing at all, nonsense | searches the whole village for a horse's egg |
| ভিজে বিড়াল | one who looks innocent but is sly | refuses to get wet, hides from every drop of water |
| গাছে কাঁঠাল গোঁফে তেল | counting chickens before they hatch | oils his whiskers and waits under the jackfruit tree |
| বিড়ালের গলায় ঘণ্টা বাঁধা | to take on a risky job nobody wants | panics that someone wants to bell him, runs |
| নাক গলানো | to poke into others' business | puts his nose into every pot and bag |
| মুখে খই ফোটা | to talk very fast and a lot | watches করিম's mouth for popcorn |
| ব্যাঙের ছাতা | things that spring up everywhere | gives every frog an umbrella in the rain |
| আঙুল ফুলে কলাগাছ | to get rich suddenly | measures fingers against the banana tree |
| এক হাতে তালি বাজে না | it takes two to make a quarrel | tries all day to clap with one paw |
| কানে তুলো দেওয়া | to ignore someone | stuffs cotton in everyone's ears * |
| লেজ গুটিয়ে পালানো | to run away scared | practises curling his tail before running |
| হাড়ে হাড়ে চেনা | to know someone through and through | ভুলু offers to check everyone's bones |
| ধরি মাছ না ছুঁই পানি | to gain without taking any risk | tries to fish at the pond without touching water |
| মাথা গরম | hot-tempered | fans করিম's head, brings a wet cloth |
| মাথায় আকাশ ভেঙে পড়া | a sudden great trouble | holds an umbrella over দাদু all day |
| হাতে চাঁদ পাওয়া | to get something wonderful | tries to catch the moon at night |
| ডুমুরের ফুল | something rarely seen | hunts for a fig flower |
| কান পাতলা | believes every rumour | measures everyone's ears |
| পায়ে পা দিয়ে ঝগড়া | to pick a quarrel on purpose | steps on everyone's feet to see what happens |
| সাপে-নেউলে | bitter enemies | asks ভুলু which of them is the snake |
| তেলে বেগুনে জ্বলে ওঠা | to flare up in anger | looks in the kitchen for frying aubergines (no fire on screen) |
| চোখে চোখে রাখা | to watch closely | stares at মিনি without blinking |
| কলুর বলদ | one who works hard for no reward | looks for the oil-press ox |
| অকালকুষ্মাণ্ড | a good-for-nothing | searches for a pumpkin out of season |
| চাঁদের হাট | a gathering of fine people | expects a market selling moons |

Used so far: চোখ তুলে দেখা, পেটে খিদে, মাথা খাওয়া, চোখে সর্ষে ফুল দেখা.

## 8. Never

- Jokes about a body (fat, thin, dark, short), religion, politics, region or any real person.
- Anything a child could copy and get hurt by: fire, the stove, electricity, medicine, climbing
  high, deep water, a plastic bag on the head.
- An animal hurt or scared for a laugh in a mean way; a child rude to a grown-up with no comeback.
- Scary, sad or dark endings. Every episode ends with everyone friends.
- Brand names, songs or characters from other shows.

## 9. Market research (2025–26) and what it means for us

- **Platforms.** Facebook reaches about 64 million people in Bangladesh, and YouTube about 50 million
  ([DataReportal 2026](https://datareportal.com/reports/digital-2026-bangladesh)). Facebook has about
  60% of social media use and YouTube about 32% ([StatCounter](https://gs.statcounter.com/social-media-stats/all/bangladesh)).
  So Facebook vertical comes first, and YouTube Shorts and landscape are second.
- **Families watch together.** The show most loved by both children and parents (Bluey) wins because
  its jokes work at two levels and parents want to watch it with their children
  ([Swinburne](https://swinburne.edu.au/news/2021/09/An-idealised-Australian-ethos-why-Bluey-is-an-audience-favourite-even-for-adults-without-kids),
  [The Conversation](https://theconversation.Com/why-are-adults-without-kids-hooked-on-bluey-and-should-we-still-be-calling-it-a-kids-show-228610)): hence section 2.
- **Local hits.** Motu Patlu works through everyday life, slapstick and characters all three
  generations know ([Wikipedia](https://Www.Wikipedia.org/wiki/Motu_Patlu)). It is also criticised
  for jokes about Motu's weight ([Daily Star](https://www.thedailystar.net/shout/news/should-you-watch-motu-patlu-1747378)),
  which is why body jokes are banned here. Gopal Bhar works through wit, a look everyone knows, and
  a light moral ([Daily Star](https://online91.thedailystar.net/life-living/news/why-gopal-bhar-continues-charm-children-and-adults-alike-4156901)).
  UNICEF reports that Meena is recognised by 97% of urban and 81% of rural children in Bangladesh
  ([UNICEF](https://www.unicef.org/bangladesh/en/meena-and-unicef)): a local character with a gentle
  lesson can reach everyone.
- **The first 3 seconds.** Most viewers who leave a short video leave in its first seconds, so
  advice for short videos puts a hook in 0–3 s and the payoff early
  ([Opus](https://www.opus.pro/blog/youtube-shorts-hook-formulas), [CapCut](https://www.capcut.com/create/short-form-video-hooks-first-3-second-patterns)).
  The exact percentages in these sources are weak, so measure our own numbers (section 10).
- **A series beats one-offs.** Recurring characters and one repeatable premise build returning
  viewers, and playlists help them watch the next one
  ([influencers-time](https://www.influencers-time.com/youtube-shorts-series-how-to-turn-viewers-into-subscribers/)).
- **Our gap.** No Bangla channel we found does idiom-literal comedy with a fixed cast. The nearest
  ones (Tuni, Tuki, ABC Cartoon Zone, Ssoftoons) make long one-off stories. Ssoftoons'
  craft is measured in memory: 18 cuts a minute, waist-up dialogue, a music bed.
- **YouTube "made for kids".** Marking a video "made for kids" turns off comments and personalised
  ads ([YouTube Help](https://support.google.com/youtube/answer/9632097)). Calling it 13+ does not
  protect a channel whose content is for children, and the FTC fined Disney $10 million in 2025 for
  wrong labels ([FTC](https://www.ftc.gov/business-guidance/blog/2025/09/protecting-children-watching-youtube-videos-lessons-learned-ftcs-settlement-disney)).
  Tanvir decides the label for each video, and the agent never chooses it.

## 10. The agent's steps, every day

1. `git pull`. Read this file and the last 10 rows of [EPISODES.md](EPISODES.md).
2. Choose the idiom (section 7), place, mood, weather, cast and joke type (section 6). Check the
   idiom's meaning.
3. Write a 6-line beat sheet in `cartoon/episodes/<id>/beats.md` (hook, setup, try 1, try 2,
   climax, meaning + twist), one line each. Check it against sections 2, 5 and 8.
4. Write `cartoon/stories/<id>.story.json` from the beat sheet (format: [README.md](README.md)).
   Count the lines (10–14) and the words per line (≤ 12).
5. Run `python -m staging daily` and look at the frames (AGENT.md section 3).
6. Write `cartoon/episodes/<id>/post.md` for Tanvir. It holds suggestions only, and the agent never posts:
   - title: `পুচু যখন "<idiom>" শুনল | পুচুর উল্টা বুঝ #<n>`
   - a two-line caption that ends with a question for the comments ("তোমার বাড়িতে কে সবচেয়ে বেশি এই কথা বলে?")
   - the time in seconds of the best cover frame (পুচু's biggest reaction)
   - the hashtags `#পুচুর_উল্টা_বুঝ #বাংলা_কার্টুন #বাগধারা`
7. Add a row to [EPISODES.md](EPISODES.md) and strike the idiom in section 7.
8. Hand over (AGENT.md). When Tanvir gives the numbers after posting (3-second hold, average
   watch %, shares, comments), write them into that episode's row. Every 10 episodes, compare the
   rows. Do more of what the best ones share (their place, cast, joke type, hook) and say so to Tanvir.
