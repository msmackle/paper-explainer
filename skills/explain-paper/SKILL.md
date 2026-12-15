---
name: explain-paper
description: Turn a research paper or any other PDF (arXiv id, URL, or path to a paper, textbook chapter, report, lecture notes, manual) into a narrated, animated explainer video pitched at a chosen audience, from a 7th grader to a graduate student. Runs the full pipeline (fetch, analysis, story, parallel scene coding with a render-and-critique loop, voiced final render, stitching). Use when the user wants to explain, animate, or make a video of a paper or document, or wants versions of one explanation for different audiences.
argument-hint: <arxiv-id | url | path/to/file.pdf> [project-dir] [--audience <preset | "description">] [--focus "..."] [--pages a-b]
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/scripts/explainer" *)
---

> **CLI:** run it as `"${CLAUDE_PLUGIN_ROOT}/scripts/explainer"` (it isn't on PATH). Wherever
> these instructions, or the skill files you read, write `explainer …`, use that path.
> If `${CLAUDE_PLUGIN_ROOT}` shows up literally (you're not in Claude Code), the plugin root is
> `~/.paper-explainer` (where `scripts/install.sh` puts it; check `$PAPER_EXPLAINER_HOME`), and
> the CLI is plain `explainer` on PATH, or `~/.paper-explainer/scripts/explainer`. Read
> `~/.paper-explainer/…` for any `${CLAUDE_PLUGIN_ROOT}/…` path.

# Explain a paper or document as a video

Arguments: `$ARGUMENTS`.
- The first is the source: an arXiv id or URL, a URL that serves a PDF, or a path to
  any PDF (a paper, a textbook chapter, a report, lecture notes, a manual).
- The optional second is the project directory (default: `./explainers/<short-slug>`,
  with the audience id appended when one was asked for, e.g. `…/photosynthesis-grade7`).
- `--audience`: who the video is for. A preset id (`grade7`, `grade12`, `newcomer`,
  `undergrad`, `graduate`; run `explainer audience` to list them), a common name for
  one ("high school", "3rd-year university student"), or any description in quotes
  ("ICU nurses with no statistics"). Default: `newcomer`. Take it from the user's
  wording too: "explain this to a 12-year-old" means `--audience grade7`.
- `--focus`: the part of the source, or the question, this video should cover.
- `--pages a-b`: read only this page range (a chapter of a longer PDF).

If the user names **several audiences**, make one project per audience from one
fetch and one analysis (see "Several audiences" below).

The CLI is `"${CLAUDE_PLUGIN_ROOT}/scripts/explainer"` (called `explainer` below). Run all steps from the user's
working directory. Run end to end to a watchable draft without stopping; the user gives notes
after watching.

**Other agent harnesses (Codex, Gemini CLI, Cursor, Copilot, OpenCode…).** The pipeline below
delegates to named agents (`paper-analyst`, `storyteller`, `scene-coder`…). If your harness
can't spawn a subagent by that name:
- spawn a generic subagent and tell it to read `<root>/agents/<name>.md` and act as that agent; or
- if there are no subagents at all, do the role yourself: read `<root>/agents/<name>.md` and follow it.
Where the steps say "in parallel", run the scene batches one after another instead. Slower,
same result.

## 0. Toolchain

Run `explainer doctor`. If it reports MISSING items, show the fix commands and
ask before installing anything. If the TTS backend isn't kokoro, offer
`explainer doctor --get-voice` (about 340 MB download, free local voice). Drafts work
without it.

Subagents may be blocked from writing report files. When `paper-analyst` or
`storyteller` returns file content instead of writing it, save it yourself
(`analysis.md`, `storyboard.yaml`) before going on.

## 1. Brief and fetch

```
explainer new <project> [--audience <audience>] [--focus "<focus>"]
explainer fetch <source> <project> [--pages a-b]
```

`new` writes `<project>/brief.yaml`: the audience profile (what the viewer knows,
how much maths, how deep, and the limits `lint-story` enforces) and the focus.
Every agent below reads it. If the audience was a free description, the profile
is a stub with the default limits: fill in `knows`, `does_not_know`, `math`,
`depth` and `tone` in brief.yaml yourself from the description, and adjust
`limits` if this audience clearly needs simpler or denser language.

Tell the user the title, the page count and the audience. Then handle what
fetch reports:
- **More than about 80 pages:** fetch refuses and prints the PDF's outline. If
  the user's request or `--focus` points at one chapter or section, re-run with
  that `--pages` range and say which you chose. Otherwise ask which part they want.
- **`warnings` in the output** (scanned pages, a guessed title): pass them on to
  the analyst, and correct a wrong title with `--title`.
- **Not a PDF / a web page:** tell the user to save or print it as a PDF. Don't
  scrape it yourself.

## 2. Analyze

Delegate to the `paper-analyst` agent with the project path. When it returns,
give the user its five-line summary.

The analysis is written for no particular audience, so it can be shared between
projects. If the source covers more than one video's worth of material and there
is no `--focus`, the analyst picks one idea and lists what it left out: tell the
user what was chosen in one line, and carry on.

## 3. Story

Delegate to the `storyteller` agent. Then tell the user, in a few lines, the
hook (first scene's narration), the scene list and the estimated duration, **as
information, not a question**, and go straight on to building. The person
usually doesn't know the paper (that's why they want the video), so asking
them to approve a story they can't judge is friction. Feedback comes after
they watch the draft.

Only stop for approval if the user asked to review the story first (e.g.
"let me see the script before you animate").

### 3b. Intuition pass (before any animation)

Text is cheap and renders are expensive, so fix understanding now:
1. Run `explainer lint-story <project>`. It shows the jargon curve, grounding and
   new terms per scene.
2. Delegate to the `intuition-critic` agent. It reads the script as the viewer
   described in brief.yaml (a 12-year-old, a third-year student…) and marks each
   beat clear, fuzzy, lost or, for audiences that already know things,
   patronizing, with rewrites.
3. If its verdict is `revise`, send its report to the `storyteller` to apply,
   then re-run lint-story. Do at most one revision round, then go on.

## 4. Shared kit (before parallel coding)

Parallel scene coders can't see each other's work, so recurring props drift
(four different-looking bowls, three kinds of record card). Before fanning out,
run **one** `scene-coder` with this job: read storyboard.yaml, list every
visual object that appears in more than one scene (props, cards, timelines,
labels, charts in the paper's style), and implement them in
`<project>/scenes/kit.py` as functions or classes, plus a short docstring
catalogue at the top. It renders a one-scene gallery (`scenes/s00_kit.py`,
not listed in the storyboard) and checks the sheet. Scene coders must import
from `kit` and only add to it by proposing changes in their report.

The kit coder also writes the **stage plan and handoffs**:
- `HOME_*` constants: the fixed position and size of every recurring object.
- `scenes/handoffs.py`: one function per scene boundary (`end_of_<scene_id>()`)
  that builds the exact frame where that scene ends and the next one begins,
  from the storyboard's bridging objects. Scene N must end by matching it, and
  scene N+1 must start from it. Without this, parallel coders guess each
  other's frames and the cuts jump.
- Boundaries the story treats as a fresh start get `cut: hard` on the scene in
  storyboard.yaml.

## 5. Build scenes

Group scenes into 3 or 4 batches of related scenes and run one `scene-coder`
agent per batch **in parallel** (a single message with multiple agent calls).
Give each its project path and scene ids, and tell it to import shared props
from `scenes/kit.py` and not edit it. Scenes are independent files, so there
are no conflicts.

When they return, collect the component ideas they proposed. If two or more
agents proposed the same pattern, mention it to the user as a runtime improvement.

## 6. Fresh-eyes review

Run `explainer render <project> -q l --sheet` for all scenes, then delegate
to the `visual-critic` agent for all scenes. Send scenes marked "needs another
pass" back to a scene-coder with the critic's notes (in parallel again).
Stop after two review rounds even if polish items remain.

Stitch a draft so the user can watch it: `explainer stitch <project> -q l`,
then run the QA gate (below) at `-q l` before handing it over.
Give them the path to `out/<slug>.mp4`, and ask for notes. Point out that they
can say things like "scene 4 is too fast" or "use a different analogy in the
hook", which go to the `revise` skill.

## 7. Final render

After the user is happy:
```
explainer blender <project> <blender scene ids...> -q h   # only if any scene has engine: blender
explainer render <project> -q h
explainer stitch <project> -q h            # soft subtitles
explainer stitch <project> -q h --burn-subs  # optional: burned-in captions
```
Then the **QA gate**: delegate to the `video-qa` agent (project path and
quality). Never hand a video to the user while `explainer qa` FAILs or the
agent says `blocked`. Fix the blockers it names (re-render those scenes,
re-stitch) and re-run QA, at most two rounds. Before re-stitching, warn the
user if the old video is open in a player. The stitcher swaps the file
atomically, but an already-open player keeps showing the old copy.

Report the final path, the duration, the audience, and the subtitle file. Suggest a
YouTube description built from analysis.md: title, link to the source (when it has
one), who it is for, and a chapter list using each scene's start time (sum the
durations from ffprobe).

## Several audiences

"Make versions for a 7th grader, a 12th grader and a third-year student" is three
videos that share a fact base, not one video with three voice tracks: the hook, the
running example, the depth and the visuals all change with the viewer.

1. Run steps 0 to 2 once, in the first audience's project.
2. For each other audience: `explainer new <project>-<audience-id> --audience <audience> --from <first project>`.
   That copies `paper/` and `analysis.md`, so nothing is fetched or analysed twice.
3. Run steps 3 and 3b for **all** audiences (in parallel if you can), and show the
   user the hooks side by side before animating anything. Scripts are cheap and
   renders are not, and this is the moment to catch a version pitched wrongly.
4. Then run steps 4 to 7 per project. Each video costs about as much as a single
   run, so say so before starting, and offer to finish one audience first.

To change the audience of an existing project: `explainer audience <project> --set <audience>`,
then re-run from step 3. Only scenes whose beats changed need re-coding.
