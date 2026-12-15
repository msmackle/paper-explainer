---
name: paper-storytelling
description: How to turn a research paper, or any other source document, into a gripping, accurate narrative pitched at a chosen audience (a newcomer by default; a 7th grader, a 12th grader, a third-year student or a specialist when brief.yaml says so). Use when writing or revising story.md or the narration of a paper-explainer video, when choosing the hook, running example, or analogy, when adapting a script to a different audience, or when a script feels like a summary instead of a story.
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/scripts/explainer" *)
---

> **CLI:** run it as `"${CLAUDE_PLUGIN_ROOT}/scripts/explainer"` (it isn't on PATH). Wherever
> these instructions, or the skill files you read, write `explainer …`, use that path.
> If `${CLAUDE_PLUGIN_ROOT}` shows up literally (you're not in Claude Code), the plugin root is
> `~/.paper-explainer` (where `scripts/install.sh` puts it; check `$PAPER_EXPLAINER_HOME`), and
> the CLI is plain `explainer` on PATH, or `~/.paper-explainer/scripts/explainer`. Read
> `~/.paper-explainer/…` for any `${CLAUDE_PLUGIN_ROOT}/…` path.

# Paper storytelling

A paper is written to *defend* a result. A great explainer is written to let the
viewer *rediscover* it. Your job is to reverse the paper's order: start from the
problem the authors felt, let the viewer feel it too, and make the key idea feel
inevitable by the time it arrives.

## Step 0: Know the viewer

The same idea told to a 12-year-old and to a third-year student is two different
videos, and neither is a watered-down copy of the other. Before writing, run
`explainer audience <project>`. It prints the project's audience from
`brief.yaml` (the `newcomer` preset when there is none):

- **viewer / knows / does not know:** who is watching and what they bring.
- **maths:** how much notation the screen and the narration may carry.
- **depth:** how much of the mechanism this video owes them.
- **limits:** scene count, minutes, words per beat and the term budget.
  `explainer lint-story` enforces these, so they replace the default numbers
  quoted in this skill (8 to 12 scenes, about 30 words a beat, 2 new terms a
  scene, 8 to 10 named terms).

What changes with the audience, and what never does:

| | Younger or further from the field | Closer to the field |
|---|---|---|
| **Hook** | A puzzle from their own life | A puzzle from their coursework or practice |
| **Running example** | Something they can hold or have seen: a playground, a recipe, a phone | The field's own smallest case: a 3×3 matrix, a toy dataset |
| **Mechanism** | The one piece the idea can't do without; the rest named as "more steps" | Every piece, and the choices a practitioner would question |
| **Maths** | Counts, sizes, proportions, pictures | Equations after the picture; derive the key one |
| **Names** | Almost none; plain handles throughout | The standard names, since they will need to search and read on |
| **`familiar` weight** | Very little is familiar: gloss "average", "model", "data" | Standard coursework is familiar: explaining it is patronizing |
| **Evidence** | One number, at human scale | The comparison, the baseline and the caveat |

What never changes: one running example, but/therefore causation, show before you
name, and accuracy. A simpler audience gets *less* of the truth, never a false
version of it. If a simplification is only roughly right, say "roughly"; if a
piece is skipped, say there is more. Record the skipped pieces in the
storyboard's `leaves_out:`. And never talk down: a 12-year-old is as smart as the
adult they will become, with less vocabulary and less patience for filler.

Write the three audience fields in storyboard.yaml (`assumes:`, `teaches:`,
`leaves_out:`) by sorting the "Prerequisites, by level" list in analysis.md
against what this viewer knows.

**Several audiences from one source** share `analysis.md` and nothing else. Write
each storyboard from the analysis, not from another audience's storyboard:
rewording a script for adults into shorter words keeps its structure, and it is
the structure (which example, which pieces, how many steps) that should differ.

## Step 1: Find the story before writing anything

Read the whole source (paper/paper.md, and look at paper/pages/*.png for figures).
Answer these in `analysis.md`; if you cannot answer one, you have not understood
it yet:

1. **The one-sentence contribution.** No jargon. "Let every word look directly at
   every other word, instead of passing notes down a line."
2. **The pain before.** What concretely failed or was slow/impossible? Find a
   *specific instance* of that failure a viewer can see.
3. **The key insight.** The single move that makes the rest work. Usually one
   idea; everything else is engineering around it.
4. **The obstacles the insight creates.** Each new mechanism in the paper exists
   because of a problem. List them as "but → therefore" pairs.
   (attention is order-blind → therefore positional encoding)
5. **The evidence.** The one or two numbers that matter, with what they are
   compared against. Copy them exactly, with page references.
6. **What it opened up.** Why anyone cares today.
7. **The running example.** One small, concrete instance (a sentence, a 3×3
   matrix, a tiny graph, a single image patch) that can carry the *whole* video.
   Concrete beats abstract every time. Small enough to show every number.
8. **Honest limits.** What the paper does not show, or where it is weak.
9. **Prerequisites, by level.** Everything a viewer needs in order to follow,
   each tagged `everyday`, `middle school`, `high school`, `early university` or
   `specialist`. The analysis stays audience-neutral; the storyteller sorts this
   list against brief.yaml.
10. **Levels of explanation.** What a truthful version with no algebra looks
    like, and the first thing that has to be left out to get there.

### Sources that aren't research papers

The source may be a textbook chapter, a report, lecture notes, a standard or a
manual. The questions still work; read them like this:

| Question | Research paper | Textbook, notes, documentation | Report, policy or briefing |
|---|---|---|---|
| 1. Contribution | What the authors add | The one idea a reader should leave with | The finding or recommendation |
| 2. Pain before | What failed before this work | The question a learner can't answer without it; the mistake people make without it | The problem that prompted the report |
| 3. Key insight | The move that makes it work | The reframing that makes the topic click | The reasoning that leads to the conclusion |
| 4. But → therefore | Each mechanism and its reason | Each step of the concept and why it is needed; each caveat and the rule it produces | Each objection and how the report answers it |
| 5. Evidence | Results vs baselines | Worked examples, derivations, canonical data, the source's own figures | The data, with who collected it and when |
| 6. What it opened up | Later work | Where the idea is used | What changes if the recommendation is followed |
| 8. Limits | What isn't shown | Where the simple model stops being true | What the report doesn't cover, and who wrote it |

Two more things apply to these sources:
- **Scope.** A paper usually holds one idea; a chapter or a report holds several.
  Pick one for this video (the `focus:` in brief.yaml, or the idea the rest
  depends on) and list the others in analysis.md as "Other videos in this source".
  A video that tours every heading of a chapter is a summary, not a story.
- **Rediscovery still applies.** A textbook states results in the order that is
  easiest to check. Tell them in the order someone would find them: the question
  first, a wrong first guess if the source or history offers one, then the idea.
  In the arc below, "the authors" becomes "whoever first faced this question", and
  if the source doesn't say who that was, pose it as the viewer's own question
  rather than inventing a history.

## Step 2: The arc

Default arc for a deep dive (6 to 12 minutes for the default audience; shorter for
younger ones, see the audience's `limits`). Adapt it, but have a reason. For a short
video, merge acts 2 and 3, keep one mechanism piece, and fold evidence and legacy
into one scene; never drop the hook, the key insight or the payoff.

| # | Act | Job | Typical length |
|---|-----|-----|----------------|
| 1 | Hook | A puzzle or a surprising fact the viewer can feel in 20 seconds. Use the running example. Never "In this video we will…". | 20–40s |
| 2 | The world before | Show the old approach working on the running example, then show it *failing*. The viewer should want a fix. | 45–90s |
| 3 | The invitation | Pose the question the authors faced. Optionally "What would you try?" and a short pause. | 10–20s |
| 4 | The key insight | Concrete first, on the running example. Name it only after it is shown. | 30–60s |
| 5–n | The mechanism | Build it piece by piece. Each piece is introduced by the problem it solves ("but… therefore…"). Show the math only after the picture, and map every symbol to something already on screen. | 1–2 min per piece |
| n+1 | Assembly | Zoom out: the full system made of pieces the viewer now owns. The paper's architecture figure should feel obvious here. | 30–60s |
| n+2 | Evidence | The key numbers, framed as answering the doubts raised earlier. | 30–45s |
| n+3 | Legacy and limits | What it opened up; what it doesn't solve. | 20–40s |
| n+4 | Recap | 3 to 5 lines, the shape of the whole idea. End on one memorable sentence. | 15–30s |

## Rules for narration

- **Beats.** Narration is a list of beats: 1 or 2 spoken sentences, at most ~30
  words, one idea each. Each beat gets its own visual change. If a beat needs no
  visual change, cut it or merge it.
- **Spoken, not written.** Short sentences. Contractions. Questions. Read it
  aloud in your head. No parentheses, no "i.e.", no citations.
- **Write for the ear.** Symbols must be speakable. Provide a `spoken:` form when
  the subtitle has math: text "QKᵀ / √d", spoken "Q times K transpose, divided by
  the square root of d".
- **But / therefore, never "and then".** Each beat should follow from the last
  by causation or contradiction. A list of facts is a summary, not a story.
- **Show before you name.** Introduce the object, let the viewer see what it
  does, then give it the paper's name.
- **One running example, used everywhere.** Switching examples costs attention.
- **Color is vocabulary.** Assign each recurring concept one color in
  storyboard.yaml and never reuse that color for anything else. Also declare
  *neutral roles* up front (`system` for the method itself and its boxes,
  `compute` for hardware or parallelism, `baseline` for prior work in charts),
  so scene coders never borrow a concept color for decoration. Give every
  concept its own hue: two concepts sharing a color is a false signal.
- **Pay off the hook with the mechanism.** If the hook poses a puzzle, a later
  beat must show the mechanism you built solving *that exact puzzle*, on the
  running example. This is usually the biggest moment of insight in the video,
  and the easiest to forget.
- **Lock the running example's numbers.** Choose the subset of the example and
  the concrete numbers once, write them in storyboard.yaml (a comment under
  `running_example:`), and reuse them in every scene. A number that changes
  between scenes (59% here, 29% there) destroys trust in all the math.
- **Bridge every scene boundary.** Carry one object across each cut: the
  scores from one scene become a row of the next scene's grid, one attention
  pattern becomes "one head". Hard cuts to a new picture are where viewers get lost.
- **Claims must match their charts.** If the narration says "a fraction of the
  cost", the chart on screen must show exactly that. Pick the comparison that
  is true, not the one that sounds best.
- **Round numbers in speech, exact numbers on screen.** Say "about twenty-eight",
  show "28.4 BLEU".
- **Accuracy is not optional.** Every factual claim must be traceable to the
  paper (page number in analysis.md) or be clearly marked as context. Never
  invent results, dates, or author motives. Simplify, but never say something
  false; if a simplification bends the truth, say so in one clause ("roughly").
- **Respect the viewer.** Assume they are smart and missing context, not slow.
  No "simply", no "obviously", no "as we all know". This holds at every age:
  for a young audience change the vocabulary and the examples, not the respect.

## Jargon and intuition

The usual failure mode: the first third is concrete and lovely, then the
mechanism details pile up and the narration turns into paper-speak. Viewers
don't notice a single hard word. They notice when hard words outnumber pictures
they can hold in their head. Manage this on purpose.

### What a concept must leave behind (not a fixed recipe)

By the time a concept is *used* to explain something, the viewer must have:
- **the need:** why we want it, on the running example;
- **the picture:** it working on the running example;
- **the plain words:** one everyday sentence they could repeat;
- **the name**, only if it earns one (see below).

That's a checklist, **not an order of beats**. If every concept climbs
"feel → see → say → name" in four beats, the video turns into a worksheet. The
viewer learns the rhythm and stops paying attention. The order, the length and
the way in should be chosen *for this concept*.

### Weight: not every concept deserves the full treatment

Tag each glossary term with `weight:`:
- **key** (1–2 per video): the paper's core idea and the thing the hook turns
  on. A set piece: a whole scene, a prediction, a payoff, and a callback later.
- **support** (3–6): needed to follow the argument. Usually one beat and one
  good picture. Often never named.
- **familiar:** the viewer already owns it (temperature, average, a magnet).
  Just use it; explaining it is patronizing.
- **aside:** engineering detail. A MUTED on-screen label or nothing, never narrated as main line.

### Ways in: pick the one that fits this concept

| Move | Shape | Good for |
|---|---|---|
| **Puzzle first** | Show something strange, then explain it | Key ideas; the hook |
| **Broken version** | Try the naive way on the example and watch it fail | Any fix or mechanism ("but → therefore") |
| **Prediction** | "What would you try?", pause, reveal | When the viewer can actually guess |
| **Contrast** | Two versions side by side, one difference | Comparisons with prior work |
| **Zoom / scale bridge** | One element up close, then all 4,096 | Going from toy to real |
| **Extreme cases** | Turn the knob to 0 and to ∞ | Parameters (temperature, noise) |
| **Analogy** | A structural mapping, and where it breaks | Abstract objects with familiar structure |
| **Quiet use** | Use it with a gloss in the same sentence, never stop to define it | Support or familiar terms |
| **Reveal / callback** | "You've been looking at one all along" | Naming something already shown |
| **Story of discovery** | What the authors tried, then what surprised them | Only when the paper documents it |

Record the choice per concept as `move:` in the glossary.

### Variety rules
- **No two consecutive concepts enter with the same move.**
- **Vary how names arrive.** "X is called Y" or "Physicists call this Y" at most
  twice in the whole video. Alternatives: the name appears as an on-screen label
  while the narration keeps going; the name comes as a punchline; "the paper's
  name for this is…"; or no name at all.
- **Vary scene shapes.** Not every scene should be "problem, picture, name,
  so-what". Some scenes are one long continuous transformation, some are a
  question and answer, some are a montage of evidence.
- **Vary beat openers.** If three beats in a row start "So…" or "Now…", rewrite them.
- **Vary pace.** Familiar material goes fast and key material slow. A flat
  tempo is as tiring as flat prose.

### When to be technical and when to be simple

Give a concept its technical name only if at least one of these holds:
- it comes up 3 or more times later, so the handle saves words;
- it is the paper's key idea, so the viewer should be able to search it afterwards;
- it appears on a paper figure we show.

Otherwise, **describe it every time** ("the polish step", not "MALA").
For proper-noun methods and long official names, say the plain handle and show
the official name as a small MUTED on-screen label for the curious.

Budget (default audience; `explainer audience <project>` gives this project's):
- at most **1 new named term per beat**, **2 per scene**, about **8–10 for the
  whole video**;
- acronyms are spoken only if the viewer will hear them 3 or more times, and are
  spelled out in `spoken:`.

After naming a term, pair the name with the plain handle for the next couple of
uses ("the score, our nudge arrows,"), then use the name alone.

### The depth dial

The **main line** is everything the viewer needs to follow the argument, in plain
words. **Engineering detail** (architecture tricks, solver order,
hyperparameters, data sizes) is compressed into one beat with a one-line purpose
each, or shown as on-screen labels without narration. Test every beat: *if this
vanished, would the viewer lose the thread?* If not, and it's dense, cut it or
make it a visual-only aside.

### Stay grounded (anti-drift)

- **Open every scene on the running example**, in plain words, before adding
  mechanism. This matters most in the second half.
- **Mention the running example in at least half the beats of every scene**
  (`anchor_words`). Method scenes are where drift happens.
- **Show each new mechanism acting on the running example** (on needle A, on the
  grid), not in general.
- **Add a "so what" beat about every 4 beats:** one plain sentence on what we now
  know and how it bears on the hook's puzzle.
- **Keep the jargon curve flat.** No scene should be much denser than the
  opening. `explainer lint-story` draws the curve.

### Intuition pumps

Choose at least one per concept and record it in the glossary's `intuition:`:
- **Structural analogy** (parts and relations correspond), plus where it breaks.
- **Extreme cases:** what happens at zero, at infinity, with one element.
- **Counterfactual:** show what goes wrong without the idea, on the example.
- **Prediction prompt:** ask, pause, then show.
- **Scale bridge:** the tiny example first, then "the same, with 4,096 of them".
- **Human-scale numbers:** "about one in ten", not "0.098".

### Glossary (required in storyboard.yaml)

```yaml
anchor_words: [needle, grid, compass, swirl, vortex]   # the running example's nouns
plain_words: [jiggle, scramble]                        # rare but self-explanatory words we chose
glossary:
  - term: score
    plain: "which way to nudge each needle to make the grid more likely"
    intuition: "a little compass at every needle pointing toward likelier grids"
    weight: key                 # key | support | familiar | aside
    move: broken-version        # how it enters (see "Ways in"); vary between concepts
    first: diffusion            # scene id where it is introduced
    aliases: [scores]
```

Before handing off, run `explainer lint-story <project>`. It must show 0 FAIL,
and every remaining WARN must be fixed or have a reason.

## Analogies

Use an analogy only if it maps *structurally* (the parts and relations
correspond) and you can say where it breaks. Show the analogy briefly, then
transfer to the real thing on the running example; never let the analogy carry
the explanation alone. Good: a query/key lookup as "a search query matched
against labels on folders, then reading the contents." Bad: "attention is like
a spotlight" (says nothing about how).

## Self-check before handing off

- Could the viewer in brief.yaml (by default, a smart 17-year-old) follow the first
  two minutes, and would they want to?
- Is every item in `assumes:` something this viewer really has, and is everything
  in `teaches:` actually taught before it is used?
- Does the screen respect the audience's `maths:` line in every `visual`?
- Is each simplification still true, and is each skipped piece in `leaves_out:`?
- Does every mechanism enter with a problem that motivates it?
- Is the running example present in at least 70% of beats?
- Is there a moment where the viewer could predict the next step themselves?
- Does the ending recap leave one sentence the viewer could repeat to a friend?
- Is every number on screen in analysis.md with a page reference?
- Does a later beat show the mechanism solving the hook's puzzle?
- Are neutral roles declared, and does every concept have a unique hue?
- Does every key or support concept leave behind its need, picture and plain words before it's used?
- Do consecutive concepts enter with different moves, and do names arrive in varied ways?
- Is the second half as grounded as the first (`explainer lint-story` curve flat)?
- Could the narration be read aloud to a member of the audience without one
  "wait, what's that?" (or, for an expert audience, one "yes, I know")?
