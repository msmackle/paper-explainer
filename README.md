# Paper Explainer

A Claude Code plugin that turns a research paper, or any other PDF, into a narrated, animated explainer pitched at the audience you choose: a newcomer by default, or a 7th grader, a 12th grader, a third-year university student, a specialist, or anyone you can describe.

> This is a fork of [kamal20122012/paper-explainer](https://github.com/kamal20122012/paper-explainer). It adds a selectable audience and support for PDFs that aren't research papers; see [Audiences](#audiences) and [Sources](#sources). The example videos below were made with the original.

![Demo: clips from the Score SDE explainer the plugin made](docs/demo.gif)

**Watch full videos it made** (narrated, with captions):
[Score-Based Generative Modeling through SDEs](https://github.com/kamal20122012/paper-explainer/releases/download/v0.3.1/score-sde-explainer-1080p.mp4) (8:49, 1080p, with Blender 3D shots) ·
[XY model manifold diffusion](https://github.com/kamal20122012/paper-explainer/releases/download/v0.3.1/xy-model-explainer-480p.mp4) (11:40, 480p draft).
Both were made end to end by the plugin from the paper's PDF.

```
/paper-explainer:explain-paper 1706.03762
/paper-explainer:explain-paper ~/Downloads/biology-ch8.pdf --pages 3-21 --audience grade7
/paper-explainer:explain-paper report.pdf --audience "city councillors, no engineering background"
```

The scenes are built in parallel, and each one is rendered, looked at, and fixed before you see it. After that you give notes in plain English ("scene 4 is too fast", "use a different analogy in the hook") and only the affected scenes are re-rendered.

## Why

Most "paper to video" tools produce narrated slides, or animation code that runs but doesn't teach. This plugin is built around two beliefs:

1. **Story first.** A paper is written to defend a result. An explainer should let the viewer *rediscover* it: start from the pain the authors felt, follow one running example throughout, and introduce every mechanism by the problem it solves. The `paper-storytelling` skill encodes that method.
2. **Intuition before jargon.** Every concept climbs a ladder: feel the need, see it work, say it plainly, and only then name it. `explainer lint-story` draws the jargon curve across the script, so you can see where it drifts into paper-speak before anything is animated.
3. **Look at every frame.** Code that runs isn't a scene that works. Every render produces a keyframe contact sheet, one tile per narration beat, which Claude reviews against the narration and the paper's facts before moving on.

## How it works

```
PDF ───new + fetch──▶ brief.yaml (audience, focus) + paper/ (text, page renders, figures)
      ──paper-analyst──▶ analysis.md        fact base, with page refs for every number; audience-neutral
      ──storyteller────▶ storyboard.yaml    scenes, beat-by-beat narration, visual directions, color vocabulary, glossary,
                                            written for the audience in brief.yaml
      ──lint-story + intuition-critic──▶ jargon curve against the audience's limits, read-through as that viewer, rewrites
                                            (before any animation)
      ──kit────────────▶ scenes/kit.py + handoffs.py   shared props, home positions, exact scene-boundary frames
      ──scene-coder ×N (parallel)──▶ scenes/*.py   Manim + explainer_kit
             └─ render → contact sheet + layout check → critique → fix (loop)
      ──visual-critic + video-qa──▶ fresh-eyes review, cut continuity, audio/sync QA
      ──stitch─────────▶ out/<slug>.mp4 + .srt
                         ▲ you give notes → /paper-explainer:revise
```

Narration lives in `storyboard.yaml`, not in code. Each scene reads its beats, speaks them with a local neural voice (Kokoro), and times its animation to the audio. Changing a sentence only re-synthesizes that sentence.

## Install

It works in Claude Code and in most other agent harnesses. Every route needs the same
system tools first.

**Prerequisites**: [uv](https://docs.astral.sh/uv/), ffmpeg, git, and Cairo/Pango (for Manim). No LaTeX needed.

```bash
# macOS
brew install uv ffmpeg pkg-config cairo pango
# Debian/Ubuntu
sudo apt install git ffmpeg libcairo2-dev libpango1.0-dev pkg-config && curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Paste this into any agent

Copy the block below into Claude Code, Codex, Gemini CLI, Antigravity, Cursor / Grok Build,
Copilot, OpenCode, Amp, Goose, Kiro, Kilo, Zed, Warp, Junie, Auggie, Qwen Code, Crush, Cline,
Factory, Devin, or any other agent with a shell. It installs the plugin the right way for that harness.

```text
Install the "paper-explainer" agent plugin from https://github.com/kamal20122012/paper-explainer for this harness:

1. Check prerequisites: uv, ffmpeg, git, and Cairo/Pango (`pkg-config --exists pangocairo`). If any are missing,
   show me the install command for my OS (brew on macOS, apt on Debian/Ubuntu) and ask before running it.
2. Install the plugin:
   - If you are Claude Code: run `claude plugin marketplace add kamal20122012/paper-explainer` and
     `claude plugin install paper-explainer@paper-explainer` (or the /plugin equivalents), then skip to step 4.
   - If this harness can install plugins straight from a GitHub repo (Copilot CLI, Devin, Factory Droid,
     Auggie, Junie, Qwen Code, Gemini CLI, Antigravity, Goose), use its native command for
     kamal20122012/paper-explainer (see the repo README's table), AND still do step 3: the plugin's skills
     call a CLI that lives in ~/.paper-explainer.
3. Run: curl -fsSL https://raw.githubusercontent.com/kamal20122012/paper-explainer/main/scripts/install.sh | bash
   (clones to ~/.paper-explainer, puts `explainer` in ~/.local/bin, links the skills into ~/.agents/skills
   and other skill folders, and builds the Python environment). Read the script first if you like; it uses no sudo.
   If this harness doesn't read ~/.agents/skills (check its docs), also link ~/.paper-explainer/skills/* into its
   skills folder.
4. Run `explainer doctor` (or ~/.paper-explainer/scripts/explainer doctor) and show me the result. Offer
   `explainer doctor --get-voice` (a free local voice, about 340 MB) if the voice isn't kokoro.
5. Tell me how to start: ask "explain this paper as a video: <arXiv id or PDF path>".
   Restart the harness if it only loads skills at startup.
```

### Per-harness commands

Commands are from each tool's docs as of December 2026. Tools change fast, so the paste-in
block above is the safest route. In every harness except Claude Code, also run the installer
(`curl … install.sh | bash`): the skills need the `explainer` CLI that it sets up.

| Harness | Install | Notes |
|---|---|---|
| **Claude Code** | `/plugin marketplace add kamal20122012/paper-explainer` then `/plugin install paper-explainer@paper-explainer` | Native. Subagents, slash commands `/paper-explainer:explain-paper`, no installer needed |
| **OpenAI Codex** (CLI / IDE / app) | Installer only | Skills load from `~/.agents/skills`. Codex plugins must live in a subfolder and drop symlinks, so there's no Codex plugin package. Custom agents are TOML, so the pipeline runs the roles itself from `agents/*.md` |
| **Gemini CLI** | `gemini extensions install https://github.com/kamal20122012/paper-explainer` | Reads `gemini-extension.json`. Skills and agents load (tested) |
| **Antigravity CLI** (`agy`) | `agy plugin install https://github.com/kamal20122012/paper-explainer` | Reads `.antigravity-plugin/plugin.json` |
| **Grok Build / Cursor** | Customize → Plugins → From GitHub Repository → `kamal20122012/paper-explainer` | Reads `.cursor-plugin/`. Or run the installer only: skills load from `~/.agents/skills` |
| **GitHub Copilot CLI** | `copilot plugin install kamal20122012/paper-explainer` | Reads `.claude-plugin/plugin.json` |
| **VS Code (Copilot agent mode)** | Enable `chat.plugins.enabled`, then *Chat: Install Plugin from Source* → the repo URL | Claude plugin format supported |
| **Devin (Desktop / CLI)** | `devin plugins install kamal20122012/paper-explainer` | Reads `.claude-plugin/`. Agents load as `paper-explainer:<name>` |
| **Factory Droid** | `droid plugin marketplace add https://github.com/kamal20122012/paper-explainer` then `droid plugin install paper-explainer@paper-explainer --scope user` | Translates agents into droids, expands `${CLAUDE_PLUGIN_ROOT}` |
| **Augment (Auggie)** | `auggie plugin marketplace add kamal20122012/paper-explainer`, then enable it in `/plugins` | Reads `.claude-plugin/` |
| **Junie** (JetBrains) | `/extensions` → Marketplaces → Add `kamal20122012/paper-explainer`, then `/extensions install paper-explainer` | Reads `.claude-plugin/marketplace.json` |
| **Qwen Code** | `qwen extensions install https://github.com/kamal20122012/paper-explainer:paper-explainer` | Converts the Claude plugin |
| **Goose** | `goose plugin install https://github.com/kamal20122012/paper-explainer.git` | Reads `gemini-extension.json` + `skills/` |
| **OpenCode** | Installer only | Skills from `~/.agents/skills` (and `~/.config/opencode/skills`) |
| **Amp** | Installer only (or `amp skill add kamal20122012/paper-explainer`) | Skills from `~/.agents/skills` |
| **Kiro** | Installer only | Skills from `~/.agents/skills` (Kiro CLI 3.7.1+) |
| **Kilo Code** | Installer only | Skills from `~/.agents/skills` |
| **Zed agent** | Installer only | Skills from `~/.agents/skills` |
| **Warp** | Installer only | Skills from `~/.agents/skills` |
| **Crush** | Installer only | Skills from `~/.agents/skills` |
| **Cline** | Installer only | Installer also links into `~/.cline/skills` |
| **Any other skills-aware agent** | `npx skills add kamal20122012/paper-explainer` + the installer | Cross-harness skills installer (about 70 agents) |
| **Aider** | No skills system | Clone the repo and `--read ~/.paper-explainer/skills/explain-paper/SKILL.md`, then follow it by hand |

**How it behaves outside Claude Code.** The skills are standard Agent Skills, so they load
anywhere. The pipeline delegates to named roles (analyst, storyteller, scene coder, critics).
Where a harness can't spawn those as subagents, the agent reads `agents/<role>.md` and does
the role itself, and parallel steps run one after another. Same result, slower.

### After installing

```
explainer doctor              # checks ffmpeg, manim, voice
explainer doctor --get-voice  # optional: free local neural voice (~340 MB)
```

## Use

| Command | What it does |
|---------|--------------|
| `/paper-explainer:explain-paper <arxiv-id \| url \| pdf> [dir] [--audience …] [--focus "…"] [--pages a-b]` | Full pipeline, straight to a watchable draft |
| `/paper-explainer:revise <dir> "<notes>"` | Apply feedback to a draft |

The skills drive a bundled CLI, `scripts/explainer`. The installer puts it on PATH as `explainer`
(`~/.local/bin`). In Claude Code it runs from the plugin folder:

```
explainer audience                      # list the audience presets
explainer new my-video --audience grade12 --focus "why attention replaces recurrence"
explainer fetch 1706.03762 my-video     # source text, page renders, figures (arXiv id, URL, or any PDF)
explainer fetch book.pdf my-video --pages 31-58   # one chapter of a long PDF
explainer audience my-video             # show this project's audience (--set <audience> to change it)
explainer scaffold my-video             # stub scene files from the storyboard
explainer render my-video qkv --sheet   # draft-render one scene + contact sheet
explainer render my-video -q h          # final quality, all scenes in parallel
explainer stitch my-video -q h          # final mp4 + subtitles
explainer lint-story my-video           # jargon curve / grounding check of the script
explainer qa my-video -q h              # audio, sync, captions, cut continuity, layout
```

## Audiences

`--audience` sets who the video is for. It is stored in the project's `brief.yaml`, and
every stage reads it: the storyteller picks the hook, the running example, the depth
and the maths for that viewer; the intuition critic reads the script *as* that viewer;
`lint-story` checks the script against that audience's limits; the scene coders and
visual critics keep the screen within what that viewer can read.

| Preset | Viewer | Length | Named terms | Maths |
|---|---|---|---|---|
| `grade7` | 7th grader, age 12 to 13 | 4 to 7 min | about 5 | none: counts, proportions, pictures |
| `grade12` | 12th grader, age 17 to 18 | 6 to 10 min | about 8 | a few simple formulas |
| `newcomer` (default) | smart adult outside the field | 6 to 12 min | about 10 | after the picture |
| `undergrad` | 3rd-year university student in a related subject | 8 to 12 min | about 12 | expected; derive the key equation |
| `graduate` | graduate student or practitioner | 8 to 12 min | about 14 | full notation |

Common names resolve to a preset (`"high school"`, `"grade 9"`, `"3rd-year university student"`).
Anything else is kept as written, e.g. `--audience "ICU nurses with no statistics"`: the
orchestrator fills in the profile from your description and starts from the newcomer limits.
`brief.yaml` is plain YAML, so you can edit any limit by hand.

**Several audiences from one source.** Ask for them in one go ("make versions for a 7th
grader, a 12th grader and a third-year student"), or do it yourself:

```
explainer new photo-g7 --audience grade7
explainer fetch biology-ch8.pdf photo-g7 --pages 3-21
#   … analyse once …
explainer new photo-g12 --audience grade12   --from photo-g7    # copies paper/ and analysis.md
explainer new photo-u3  --audience undergrad --from photo-g7
```

The source is fetched and analysed once; each audience then gets its own story, scenes and
render. They are separate videos, not one video re-voiced, so each costs about as much as a
single run. The scripts are written and shown to you side by side before anything is animated.

## Sources

The source can be an arXiv id or URL, any URL that serves a PDF, or a PDF on disk: a paper,
a textbook chapter, a report, lecture notes, a standard, a manual. For anything that isn't
already a PDF (a web page, a Word file, slides), save or print it to PDF first.

- **Long PDFs.** One video explains one idea. Past about 80 pages, `fetch` stops, prints the
  PDF's outline and asks for `--pages a-b`. Page numbers in the analysis are the PDF's own.
- **Focus.** `--focus "…"` names the part or question to cover. Without it, the analyst
  picks the idea the rest depends on and lists what it left out as candidates for other videos.
- **Non-papers.** The storytelling method was written for papers (contribution, prior work,
  results). For other kinds of document the skill maps each question to its counterpart,
  e.g. "evidence" becomes the source's worked examples and figures.
- **Scanned PDFs.** With no text layer the analyst reads the page images, which is slower
  and less exact. Run OCR first (`ocrmypdf in.pdf out.pdf`) if you can.
- **Titles.** PDF metadata is often wrong ("Microsoft Word - final_v3.docx"), so the title
  falls back to the largest text on the first page. Override it with `--title`.

## What's inside

```
.claude-plugin/   plugin + marketplace manifests
skills/           explain-paper, revise (slash commands)
                  paper-storytelling, manim-scene-craft, visual-critique, blender-shots (know-how)
agents/           paper-analyst, storyteller, intuition-critic, scene-coder, visual-critic, video-qa
scripts/explainer CLI wrapper (runs the runtime through `uv run --frozen` from the committed uv.lock;
                  venv cached in ~/.cache/paper-explainer)
runtime/          explainer_kit: NarratedScene (camera, captions, layout check), components, LaTeX-free eq(),
                  TTS, keyframes, stitch, qa, lint-story, audience presets (brief.py), optional Blender shots
examples/xy-model/    worked example: manifold-aware diffusion for the XY model (arXiv 2602.07548)
examples/attention/   worked example: "Attention Is All You Need" (made before the jargon checks)
```

## Examples

`examples/xy-model/` explains *manifold-aware diffusion for the 2D XY model*
(arXiv 2602.07548) to someone with no physics background, in 13 scenes and about 12 minutes. It
is the reference for the current pipeline: glossary with weights and moves, a
flat jargon curve, a shared kit with home positions, and `handoffs.py`, so every
scene boundary matches exactly.

```
explainer fetch 2602.07548 examples/xy-model
explainer render examples/xy-model -q l -j 4 && explainer stitch examples/xy-model -q l
```

`examples/attention/` is a complete project for *Attention Is All You Need*: analysis, a 10-scene storyboard, and scene code. Paper sources aren't shipped; fetch them first:

```
explainer fetch 1706.03762 examples/attention
explainer render examples/attention -q m && explainer stitch examples/attention -q m
```

It predates the jargon checks, and `explainer lint-story examples/attention` shows its later scenes drifting into jargon. That makes it a useful before-and-after for the storytelling rules.

## What to expect

- **Time:** a 10–12 minute video takes about 1–2 hours end to end on a laptop
  (most of it is agents writing and reviewing scenes). Draft renders take
  minutes. Optional Blender shots at 1080p can take an hour or more each.
- **Usage:** it's agent-heavy: dozens of subagent runs per video. Expect it to use
  a meaningful share of your Claude plan.
- **Quality:** drafts are watchable and accurate to the paper. They aren't
  hand-animated. Give notes with `/paper-explainer:revise` and iterate.
- **Everything runs locally:** rendering, voice (Kokoro, about 340 MB once), QA. No API keys.
- **Optional:** Blender 4.2+ on PATH for `engine: blender` 3D shots.

## Roadmap

- True 3D Manim scenes (ThreeDScene) alongside the Blender path
- Re-animate the paper's own plots from extracted data
- An interactive web companion (Distill-style) generated from the same storyboard
- More voices and languages; optional ElevenLabs backend

## License

[PolyForm Noncommercial 1.0.0](LICENSE). Free for personal use, study, research, teaching,
and use by schools, charities and public research or government bodies. **Commercial use is not
allowed**, including selling the plugin, offering it as a paid service, or making videos for a
commercial purpose with it. For a commercial license, open an issue.

Third-party tools it runs (Manim, Kokoro, ffmpeg, Blender) keep their own licenses. Figures
taken from a paper stay under that paper's license.
