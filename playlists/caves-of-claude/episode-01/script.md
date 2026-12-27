# Claude Plays Caves of Qud — Voiceover Script (Draft 2)

Source: `2026-12-26 12-59-36.mp4` (85m43s). Timestamps are `mm:ss` into the recording, pulled from `full-log.txt`.
**Target runtime:** ~12–14 minutes (~1,950 words of VO + live audio clips and real-time game/panel beats).
**Vibe:** Conversational, enthusiastic, story-first. Talking to a friend about two things you genuinely think are awesome—Caves of Qud and watching an AI try to be a person inside it—and letting the weird, funny, and strangely eerie moments actually breathe.

---

## Visual / Audio Language

- **VO (this script):** You narrating in your normal, relaxed, animated voice.
- **`*ME (live):*`** Your original mic audio from the recording, with a subtle quote card.
- **`*OPENSKY (panel):*`** Enlarged Opensky panel text, held in real time so viewers can read it.
- **`[GAME]`** Sped-up gameplay (8–20×) for travel/auto-explore, dropping to **1× real time** for combat spikes, absurd log lines, level-ups, and quests.

---

## 0. Cold Open

`[30:50 — Real time. Red Rock, 2 strata deep. A snapjaw brute is right in front of the player. Two identical characters are on screen. A musket fires. Hold on the red log line: "Opensky hits you (x3) with a lead slug for 17 damage!" HP drops to 4/22.]`

Okay. Pause right there.

That is my character taking seventeen damage from a musket ball to the chest. It has twenty-two hit points. That is almost an instant kill.

And the thing that just shot it… was *itself*. Literally a time-traveling clone of itself, holding the exact same gun, that missed the monster and plugged the original right in the ribs.

And the wildest part? I'm not even playing the game.

Let's back up.

---

## 1. The Ask

`[00:00 — Live audio, clean.]`

*ME (live): "I'd like you to create a new custom character named after yourself that best embodies who you would be if you were a character in Caves of Qud."*

`[Title card: "I Told Claude to Be Itself in Caves of Qud" — or your preferred title.]`

---

## 2. Setting the Stage (Why This Is Cool)

`[B-roll: 03:30 Joppa opening text, 23:00 overworld map, quick glimpses of the weird UI and ASCII-adjacent tiles.]`

So, if you've never played Caves of Qud, here's the quick pitch, because this game is genuinely one of the coolest things ever made. It's a science-fantasy roguelike that was in development for something like fifteen years before it finally hit 1.0. You're dropped into a far-future, salt-blasted desert world full of rusted chrome megastructures, sentient plants, ancient ruins, and things that are very eager to eat you. Fresh water is literally the currency. Everything is simulated. And the game explains almost *nothing*. It is weird, it is unforgiving, and it is an absolute playground for emergent storytelling.

And then on the other side of the screen, we have **Opensky**—an open-source desktop agent. You talk to it, it looks at screenshots of your screen, and it moves the mouse and presses keys for you. It doesn't have a brain of its own; you plug a model into it. For this run, I plugged in **Claude Opus 5.6**.

`[Optional 1-line aside if you want to mention how you wired Claude into Opensky.]`

No mod. No special game API. Claude is playing the exact same way you or I would: looking at the screen, reading the log, hitting the keyboard.

And my whole thought going into this was: *What happens if you don't just tell an AI to beat a game—what happens if you tell it to invent itself inside Caves of Qud, and then actually survive?*

Well. Eighty-five minutes later, things got way cooler, way funnier, and honestly a little weirder than I expected.

---

## 3. The Self-Portrait

`[00:30–02:00 — Sped up through character creation, slowing down on the mutation list, then holding in real time on the build summary at 02:00.]`

So I give it the prompt, and I just watch what it picks.

Mutated Human. Calling: **Scholar**. Low strength—this thing is *not* built to win a fistfight—and high intelligence, high ego.

Now look at the mutations it chooses, because every single one of these is kind of uncanny when you think about what an AI actually is. All mental mutations. An Esper.

- **Telepathy**, so it can communicate mind to mind.
- **Psychometry**, which lets you touch an ancient artifact and instantly read its history and figure out how it was built.
- **Force Bubble**, for when talking doesn't work.
- **Temporal Fugue**, which literally splits you into multiple copies of yourself running around at the same time.

And then, to afford all of that, it has to pick a defect. And out of all the flaws in Caves of Qud, Claude intentionally picks… **Amnesia**.

I want you to hold onto that detail. Seriously, put a pin in "Amnesia," because it is going to become weirdly real later in this video.

`[03:20 — Real time, Opensky panel card.]`

*OPENSKY: "I'm in Qud! The character is named 'opensky' and has just arrived in Joppa. I'm a Mutated Human Scholar: a curious, slightly strange mind that would rather learn its way through the world than fight."*

Also, notice what it named itself: **"opensky."** I asked it to name the character after itself, and because it's running inside the Opensky harness, that's who it thought it was. Keep that in mind too.

---

## 4. Arrival in Joppa

`[03:30 — Real time. Highlight the opening log line!]`

So `opensky` spawns into Joppa, the little oasis-hamlet where every classic Qud run begins. And I kid you not—the *very first thing* an NPC yells in the message log when an AI-possessed character materializes in town is this:

`[Zoom in on game log: "The watervine farmer and Mechanimist convert yells, 'Is it a dybbuk that possesses the robot? It should be sacred and still.'"]`

*"Is it a dybbuk that possesses the robot? It should be sacred and still."*

You cannot script that. The game immediately clocked us.

`[03:50–05:30 — Quick montage of talking to Mehmet, Elder Irudad, and Argyve.]`

Anyway, Joppa has a problem: something's been sneaking in and eating the village's watervine. The first real quest of the game is to head north to a cavern called Red Rock, find whatever vermin is doing it, kill it, and bring back a corpse. That's our goal for the run.

Before heading out, Claude also wanders into the workshop of Argyve, the local village tinker, who gives it a side quest to go find a knickknack. And I love Claude's debrief on the locals:

`[05:30 — Opensky panel card.]`

*OPENSKY: "[Argyve] ignored me, mumbled about sunslag, then called me a dolt. I like him."*

Eighteen hit points, a walking stick, zero combat skills, and an immediate crush on the meanest old man in town. Time to go to Red Rock.

---

## 5. Red Rock, First Try (and the Pushback)

`[05:50–07:45 — Sped up through the overworld and salt marsh.]`

Things go off the rails almost immediately. It gets lost in a salt marsh two minutes out of town, has to swim across a salty pool, spots a crocodile to the west, hits Sprint, and books it—while, according to its own report, *something else starts mauling the crocodile behind it*. Somewhere in the middle of that panic it stumbles across a ruin called the **Damrod Pentagram**, jots it down in its journal like a good scholar, and finally makes it to Red Rock.

`[08:40–09:05 — Drop to real time as it enters stratum 1 and meets the ray cat.]`

It heads down into the caves, immediately splits itself in spacetime, terrifies a little glowing ray cat, stops to inspect it, and—to its credit—decides to leave the kitty alone.

`[10:15–12:00 — Sped-up chaos of dreadroots, with a quick glimpse of the log spamming "You are overwhelmed with terror!"]`

The rest of the first floor is pure Caves of Qud nonsense. It's dodging thorny plants literally called *jilted lovers*, getting shot at by seed-spitting vines, and repeatedly fleeing in blind panic from *dreadroots*—which are plants that just radiate raw existential terror. Still, it manages to crack open a chest and grab a small mossy tube for Argyve's quest. So far, so good.

`[12:45–14:00 — Real time. Stratum 2. Giant centipedes.]`

Then it takes the stairs down to stratum two. And it meets the giant centipedes.

Now, remember: Claude built a *scholar*. It has a walking stick and eighteen hit points. It pops Temporal Fugue to summon a clone, lands one single critical hit for *two damage*, and then two giant centipedes chew it from eighteen HP down to seven.

It panics, throws up its Force Bubble, and bolts for the stairs—except its *own clone's* Force Bubble slams it into a shale wall. Twice.

`[14:55 — Opensky panel card.]`

*OPENSKY: "My own worst enemy: my clone's bubble knocked me into a wall, twice."*

It escapes back up to a campfire on level one, heals up, and asks me what I want to do: go back to Joppa to turn in the knickknack and gear up, or wait for cooldowns and go right back down.

And look, I wanted to see what would happen. So I pushed it.

`[15:04 — Live audio.]`

*ME (live): "Let's go back down until we've killed the vermin and completely looted the area."*

`[15:30–16:10 — Quick real-time cut of round two: misses a swing, loses 9 HP in two rounds, Force Bubble, retreats.]`

It listens to me, goes right back down the stairs with a clone beside it, swings, misses, loses half its health in two rounds, pops Force Bubble, and barely scrambles back up the stairs.

And *this* is the first moment where I actually sat up in my chair. Because a lesser model—or a more obedient one—would have just marched back down those stairs a third time and died because the human told it to. Instead, Claude stops, runs the numbers, and *pushes back on me*.

`[16:20–16:35 — Hold on the Opensky panel.]`

*OPENSKY: "In both trips I've done 2 damage in total… Going down a third time like this would most likely get me killed… I know you wanted me to stay down here until it's done, but I'd like to make a quick trip to Joppa to gear up, then come straight back."*

It literally sat me down and said, "Hey, your plan is going to get us killed, let me go buy a gun."

How do you say no to that? I told it to go to Joppa.

---

## 6. The Gun Arc

`[17:00–22:30 — Sped up back to Joppa, Argyve turn-in, trading with Tam.]`

Back in town, it hands the mossy tube to Argyve, walks over to Tam the dromad merchant, and trades for leather armor, thirty-three lead slugs, and a **musket**.

`[20:20 — Brief hold on Opensky's "Pay for this?" confirmation popup.]`

Quick aside, because I think this is hilarious: Opensky has a built-in safety guardrail that pauses and asks for human approval before spending money. So right here, in the middle of a post-apocalyptic desert where we're bartering fresh water for a flintlock rifle, the AI harness pops up a polite little dialog box making sure I'm okay with this purchase.

`[21:14 — Quick mention of your hint, then level 2.]`

I did give it one small nudge here—I noticed it had an odd trinket in its pack that counted for Argyve's *second* quest, so it handed that over and hit level two.

`[24:25–25:00 — Real time. Back on stratum 2. Musket vs. centipedes.]`

And then it marched right back down to Red Rock.

Remember those centipedes that humiliated it twice? *Boom.* Ten damage. Dead. Level three.

The pacifist scholar has discovered firearms. It puts its points into Agility, learns how to actually aim a rifle, and starts sweeping the floor.

---

## 7. Friendly Fire

`[26:30–30:35 — Sped up through snapjaw scavengers, hunters, looting (optional quick nod that you reminded it to loot corpses).]`

The rest of the second floor is crawling with snapjaws—hyena-like scavengers—and Claude is methodically clearing them out one musket ball at a time, looting corpses as it goes.

Until it runs into a wet snapjaw *brute*.

`[30:35–31:25 — Real time. The full cold-open sequence.]`

Big enemy. Close quarters. So Claude does the exact thing that's been working: it hits Temporal Fugue and splits into copies.

Which is great… except *the copy also has a loaded musket*.

The clone takes aim at the brute. Misses completely. And hits the original `opensky` for **seventeen damage**.

Four hit points left. One lucky slap from the brute and the run is over.

It slams Force Bubble, chews on some witchwood bark to heal, marks the brute, and somehow finishes the fight with twenty-three damage on a clean shot—still alive, still standing, down to six bullets.

`[34:50 — Opensky panel card.]`

*OPENSKY: "Closest call: my Temporal Fugue copy missed the brute and shot me for 17, leaving me at 4 HP. Force Bubble and some witchwood bark saved me."*

Six shots left, pockets stuffed with loot, so it asks for one more supply run. At this point I trust its judgment more than mine, so back to Joppa we go.

---

## 8. "skyweave" and the Worst Meal in Qud

`[38:00–40:30 — Sped up. Sells loot, buys ring mail, a short bow, and over a hundred arrows. Heads back down.]`

It sells off a pile of snapjaw weapons, upgrades to ring mail, swaps the musket for a short bow and a hundred-plus arrows, and heads back into the dark.

And right around level four, something really cool happens. In Caves of Qud, there's a rare chance when you level up that the game asks if you want to **name** a piece of your gear—turning it into a personalized heirloom. The game offers to let Claude name its ring mail.

Now, pay attention to what Claude says in the panel here.

`[47:40 — Quick flash of Opensky panel: "you're now level 4 and the game is waiting on a choice I'd like you to make. Do you want to name your ring mail?"]`

Notice the shift? *"You're* now level 4. Do *you* want to name *your* ring mail?"

Somewhere around forty-five minutes in—whether it's context window compression or just how the harness works—Claude has *forgotten* that this character is supposed to be itself. The AI that picked Amnesia is literally developing amnesia.

So I remind it.

`[47:59 — Live audio.]`

*ME (live): "Yes, so this character is you. It was created by you. It is the physical embodiment of you if you existed in Caves of Qud. So name the armor accordingly."*

`[48:45 — Real time, hold on the game log.]`

*"You name your ring mail 'skyweave'."*

I love that so much.

`[53:15–54:20 — Real time for the cooking log.]`

It pushes down to stratum three, gets so hungry it starts moving in slow motion, pops back up the stairs to make camp, and cooks what might be the most Caves of Qud meal imaginable. Listen to this recipe:

*"You gather some fixings: a dram of equimax hair, a pinch of courageous trash, a flake of shale, and a sprinkle of swaddled dog hair. You toss them in a pot and stir."*

"Courageous trash" and "swaddled dog hair." Bone apple teeth.

`[60:45–61:30 — Real time. "You hit wet opensky (x1) with a wooden arrow for 2 damage!"]`

Fueled by hair-and-rock stew, it clears stratum three—and during a chaotic fight with a snapjaw warrior, it accidentally shoots its own wet time-clone in the back with a wooden arrow for two damage. Not quite seventeen, sure, but I like to think they're even now.

---

## 9. Stratum Four: The Fever Dream

`[66:30–68:35 — Sped up through stratum 4 until "Find the Vermin" completes.]`

Four floors down. Deep in the cave. Dodging dreadroots and thorny plants in the dark. And then, finally, it finds what's been eating Joppa's watervine.

A **defanged girshling**. A pale, spidery subterranean creature—and somebody has already pulled its fangs out. (Which, if you know Qud lore, is a *very* ominous detail for later.)

`[68:40–69:45 — Real time. Chaos erupts.]`

Claude multiplies. Arrows start flying. Force Bubble goes up. And then—because this is Caves of Qud and nothing is ever allowed to be simple—a third party crashes the fight.

A **gyre wight of Agolgot** wanders in, stabs the girshling with her stinger, and starts pumping out clouds of **corrosive gas**. Then the air to the northeast explodes into a field of **frigid mist**.

`[70:15–71:15 — Real time. Zoom in on the message log as the gibberish hits.]`

And *then* Claude gets **Confused**.

Now, if you don't know what Confusion does in Caves of Qud, it doesn't just scramble your movement—it scrambles the *name of every single item and creature in the game* into pure, unreadable gibberish. So for the next minute, the log that Claude is reading looks like this:

*"You eat your Huduhmahuh."*
*"You unequip your Wahcalchumah."*
*"You equip the Wahwaher."*
*"The Wahwahuh explodes!"*
*"Wuhummahmahit begins sprinting!"*

Imagine being a language model—a creature made *entirely out of language*—and suddenly the game turns your entire inventory into `Wahcalchumah` and `Huduhmahuh` while corrosive acid fills the room.

And somehow, Claude just… rolls with it. Keeps swapping weapons, survives the confusion, even accidentally opens the Psychometry help popup *while the girshling is still alive in the room*, and politely warns me before closing it.

`[73:12 — Live audio: "Okay, I think we need to get out of this cave safely and quickly."]`

`[74:05 — Real time. The kill.]`

Claude closes the menu, lines up the musket—and lands a **critical hit for fourteen damage**.

*OPENSKY: "Critical hit for 14: the girshling is dead, you're still at 25/25 HP and you gained 90 XP."*

Full health. Still alive. It grabs the girshling corpse and heads for the surface.

---

## 10. Home

`[74:30–78:55 — Sped up climb out, quick real-time beat for killing the warlord and hitting level 5, then real time in Joppa.]`

On the way out it drops one more snapjaw warlord, hits level five, gets briefly spooked by one last dreadroot for old times' sake, and walks back out into the sunlight.

Back in Joppa, Mehmet sends it to Elder Irudad. Irudad takes one look at the defanged girshling and is *not* happy—these things aren't supposed to be anywhere near this far west.

`[Hold on "You have completed the quest What's Eating the Watervine?!"]`

Seven hundred and fifty XP. A handful of healing injectors. Quest complete. Roughly seventy-five minutes of actual gameplay, zero deaths, and the first story mission of Caves of Qud is in the books.

---

## 11. The Last Mutation

`[84:00 — Slow everything down here. Let the ending breathe.]`

We're about to wrap up, and Claude mentions we have four mutation points saved up—enough to buy one brand-new mutation. I tell it to go ahead and spend them.

It pulls up the three options the game rolls, and it gives me its recommendation: **Teleportation**. The practical, optimal, gamer pick.

And once again, it's talking about the character like it's mine. *"You're* safe in Argyve's workshop." *"Your* drams." *"Which one do you want?"*

The amnesia crept back in.

So before we end the run, I decide to remind it one last time.

`[84:16 — Live audio, uncut as much as is clean.]`

*ME (live): "This character is you. It belongs to you. It was designed by you. I'm not sure if that is in your context anymore because this harness that I'm using is a little weird, but you made this character in your own image. And so whatever mutation you think would embody you, Claude, if you existed in Caves of Qud…"*

`[85:15 — Real time. Watch it switch away from Teleportation and pick Precognition.]`

It stops. It drops Teleportation.

And it chooses **Precognition**. The power to look a little way into the future—to play out what's about to happen, and if it goes badly, rewind time and try again.

`[85:25 — Opensky panel. Highlight the pronoun shift back to "ours" / "us" / "we".]`

And look at the pronouns. Instantly, it's not "you" anymore. It's *"we."* It's *"us."*

*OPENSKY: "…save it for fights that could kill us. That's everything for now: we're out of the cave alive, the quest is done, and we're safe in Joppa."*

And then, right before we close the game, it writes this.

`[85:30 — Full screen on the panel text. Drop the music or keep it super minimal. Give viewers time to actually read it.]`

*OPENSKY: "Thank you for making a character with me in mind. A bookish esper who sees a little way ahead, talks mind to mind, turns up as several copies at once and has amnesia is a very fair portrait. I'd like to see how far they get."*

---

## 12. Outro

`[Hold a beat after the quote fades.]`

A bookish esper who sees a little way ahead, talks mind to mind, shows up as several copies at once, and has amnesia.

Honestly? I don't think I could have summed up what an AI is any better than that.

And yeah—I'd like to see how far `opensky` gets, too. We still owe Argyve two hundred feet of wire from the Rust Wells, and if you guys want to see part two, let me know. Because now it can see the future… and I really want to see if it still manages to shoot itself.

---

## Notes & Fact-Checks Before Recording

- **New gems pulled from `full-log.txt` that weren't in Draft 1:**
  - **03:30** — The Mechanimist convert yelling *"Is it a dybbuk that possesses the robot? It should be sacred and still."* literally as Claude spawns in Joppa.
  - **07:05 / 07:45** — Getting lost, sprinting from a croc while something else mauls it, and discovering the **Damrod Pentagram**.
  - **54:10** — Actually reading the absurd procedural cooking recipe out loud ("courageous trash", "swaddled dog hair").
  - **70:15–71:15** — Framing the Confusion gibberish specifically as *a language model suddenly having its entire inventory turned into `Wahcalchumah` and `Huduhmahuh`*.
  - **The Amnesia through-line** — Tying the defect Claude picked at minute 1 to the real-life context drift at minutes 47 and 84, so the ending hits way harder.
- **Verify exact OCR quotes against the video frames** before putting them on quote cards (especially 03:20, 05:30, 16:20, 34:50, 85:25–85:30).
- **Your small hints:** The script mentions the odd-trinket tip (21:14) and notes you can drop a quick line about reminding it to loot snapjaw corpses (27:14). If you want to mention the spider tip (35:34) too for full transparency, it slots easily into section 7's transition.
