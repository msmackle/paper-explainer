---
name: revise
description: Apply conversational feedback to a paper-explainer video, such as "scene 3 is too fast", "use a different analogy in the hook", "make the equation bigger", "fix the overlap at 1:20", or "change the voice". Edits only what is affected and re-renders those scenes. Use whenever the user gives notes on a draft or final explainer video.
argument-hint: <project-dir> "<feedback>"
allowed-tools: Bash("${CLAUDE_PLUGIN_ROOT}/scripts/explainer" *)
---

> **CLI:** run it as `"${CLAUDE_PLUGIN_ROOT}/scripts/explainer"` (it isn't on PATH). Wherever
> these instructions, or the skill files you read, write `explainer …`, use that path.
> If `${CLAUDE_PLUGIN_ROOT}` shows up literally (you're not in Claude Code), the plugin root is
> `~/.paper-explainer` (where `scripts/install.sh` puts it; check `$PAPER_EXPLAINER_HOME`), and
> the CLI is plain `explainer` on PATH, or `~/.paper-explainer/scripts/explainer`. Read
> `~/.paper-explainer/…` for any `${CLAUDE_PLUGIN_ROOT}/…` path.

# Revise an explainer

Arguments: `$ARGUMENTS`

1. **Locate.** Find the affected scenes. A timestamp ("at 1:20") maps to a scene
   by summing scene durations in storyboard order
   (`ffprobe -v error -show_entries format=duration -of csv=p=0 <mp4>`), then
   to a beat via that scene's `.beats.json`.
2. **Classify the note:**
   - *Narration or story* (wording, analogy, order, accuracy): edit
     `storyboard.yaml`. Follow the paper-storytelling skill. If the beat count
     of a scene changes, the scene code must change too.
   - *Visual* (layout, size, color, motion, clarity): edit the scene file,
     following the manim-scene-craft skill.
   - *Pacing*: "too fast" usually means beats are too dense. Split a beat or
     add a `self.wait()` after key reveals. "Too slow" means merging beats or
     tightening the `run_time`s.
   - *Global* (voice, speed, colors): `voice:` in storyboard.yaml; speed via
     `speed = 0.95` on scenes or the `PAPER_EXPLAINER_SPEED` env var; colors in `colors:`.
     These affect every scene, so re-render all of them.
   - *Audience* ("too hard for my 12-year-old", "this is for final-year students,
     skip the basics"): a note about pitch in one or two scenes is a narration
     note; fix those beats to fit `explainer audience <project>`. A change of
     audience is a new story: `explainer audience <project> --set <audience>`,
     re-run the `storyteller` and the intuition pass, then re-code the scenes whose
     beats changed. To keep the old version as well, make a sibling project
     instead: `explainer new <project>-<audience-id> --audience <audience> --from <project>`.
3. **Apply** the smallest change that addresses the note. For several unrelated
   scenes, use parallel `scene-coder` agents.
4. **Verify:** `explainer render <project> <ids> -q l --sheet` and Read each
   sheet. Fix anything the change broke.
5. **Re-stitch** at the quality the user was watching, and report what changed,
   scene by scene, in one line each.

Audio is cached by text, so changing one beat's narration only re-synthesizes that beat.
