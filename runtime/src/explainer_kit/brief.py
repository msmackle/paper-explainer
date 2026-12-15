"""The project brief: who the video is for, and what part of the source it covers.

    explainer new <project> --audience grade7 [--focus "..."]
    explainer audience                 list the presets
    explainer audience <project>       show (or change) a project's audience

`brief.yaml` lives in the project folder. Every agent reads it, and
`explainer lint-story` takes its limits from it, so the same source can be
told to a 7th grader, a 12th grader and a third-year university student
without editing any skill. The file is plain YAML and meant to be edited:
tighten or loosen `limits:` for an audience no preset fits.

A project with no brief.yaml uses the `newcomer` preset, which is the audience
the pipeline was originally written for.
"""

from __future__ import annotations

import copy
import re
import shutil
from pathlib import Path

import yaml

DEFAULT = "newcomer"

# limits:
#   rare_zipf          wordfreq Zipf score below which a spoken word counts as uncommon
#   beat_words         most words in one beat
#   terms_per_scene    most new named terms in one scene
#   terms_total        most named (key + support) terms in the whole video
#   min_grounding      least share of a scene's beats that touch the running example
#   scenes / minutes   target size of the video
PRESETS: dict[str, dict] = {
    "grade7": {
        "label": "7th grader (age 12 to 13)",
        "persona": "a curious 12-year-old who likes science videos and has never heard of this topic",
        "knows": [
            "arithmetic, fractions, decimals and percentages",
            "reading a simple bar or line chart",
            "everyday physical intuition: speed, weight, temperature, mixing, sorting",
        ],
        "does_not_know": [
            "algebra beyond one unknown, functions, logarithms, vectors, probability rules",
            "any vocabulary of the field, or how research is done and published",
        ],
        "math": "No equations and no symbols on screen. Quantities are counts, sizes, "
                "proportions ('about one in ten') and pictures.",
        "depth": "The question, the core picture and why it matters. Keep the one mechanism the "
                 "idea can't do without and drop the rest by name ('there is more to it, but "
                 "this is the heart'), rather than rushing through all of it.",
        "tone": "Warm, concrete and brisk. Everyday objects, short sentences, real questions. "
                "Never cute, never talking down.",
        "limits": {"rare_zipf": 3.9, "beat_words": 22, "terms_per_scene": 1, "terms_total": 5,
                   "min_grounding": 0.6, "scenes": [5, 8], "minutes": [4, 7]},
    },
    "grade12": {
        "label": "12th grader (age 17 to 18)",
        "persona": "a sharp 17-year-old in the final year of high school, taking maths and science",
        "knows": [
            "algebra, functions and graphs, exponentials and logarithms, basic trigonometry",
            "basic probability and averages; what a derivative is, loosely, as a rate of change",
            "school physics, chemistry and biology at an introductory level",
        ],
        "does_not_know": [
            "linear algebra, multivariable calculus, statistics beyond the mean and spread",
            "the field's vocabulary and its standard methods",
        ],
        "math": "A few simple formulas are welcome if every symbol is tied to something on "
                "screen. No matrix notation, integrals or summation signs without a picture first.",
        "depth": "The full argument in plain words, with the main mechanism built step by step. "
                 "Engineering detail is compressed or left as on-screen labels.",
        "tone": "Direct and curious, the way a good teacher talks to a strong student.",
        "limits": {"rare_zipf": 3.6, "beat_words": 28, "terms_per_scene": 2, "terms_total": 8,
                   "min_grounding": 0.5, "scenes": [7, 10], "minutes": [6, 10]},
    },
    "newcomer": {
        "label": "smart newcomer (adult, no background in the field)",
        "persona": "a smart, curious adult who has never studied this field, knows high-school "
                   "maths and likes good explanations",
        "knows": [
            "high-school maths and science",
            "general knowledge an interested adult picks up from reading",
        ],
        "does_not_know": [
            "the field's vocabulary, notation and standard methods",
        ],
        "math": "Show the maths only after the picture, and map every symbol to something "
                "already on screen.",
        "depth": "A deep dive: the full argument and each piece of the mechanism, each "
                 "introduced by the problem it solves.",
        "tone": "Respectful and conversational. Assume they are smart and missing context.",
        "limits": {"rare_zipf": 3.4, "beat_words": 32, "terms_per_scene": 2, "terms_total": 10,
                   "min_grounding": 0.5, "scenes": [8, 12], "minutes": [6, 12]},
    },
    "undergrad": {
        "label": "3rd-year university student in a related subject",
        "persona": "a third-year undergraduate in a subject close to this one, who has done the "
                   "first two years of the degree but has not met this topic",
        "knows": [
            "the first two years of the degree the source belongs to: its core courses, "
            "standard notation and everyday vocabulary",
            "calculus, linear algebra, and introductory probability and statistics",
            "how to read a plot, a table of results and a simple derivation",
        ],
        "does_not_know": [
            "this specific topic, the specialist literature around it, or its recent methods",
        ],
        "math": "Equations are expected. Derive the key one, state the others, and still show "
                "the picture first. Standard notation needs no gloss; anything specific to the "
                "source does.",
        "depth": "The whole mechanism, including the choices a practitioner would ask about, "
                 "and an honest reading of the evidence and its limits.",
        "tone": "Collegial and efficient: a good senior student explaining it at a whiteboard.",
        "limits": {"rare_zipf": 3.2, "beat_words": 34, "terms_per_scene": 3, "terms_total": 12,
                   "min_grounding": 0.4, "scenes": [8, 12], "minutes": [8, 12]},
    },
    "graduate": {
        "label": "graduate student or practitioner in the field",
        "persona": "a graduate student or working practitioner in this field who has not read "
                   "this particular source",
        "knows": [
            "the field's standard methods, notation and vocabulary",
            "the usual baselines, datasets or reference results",
        ],
        "does_not_know": [
            "what is new in this source, and the reasons behind its choices",
        ],
        "math": "Full notation is fine. Spend the time on what is new, not on definitions.",
        "depth": "What is new, why it works, how it compares, and where it breaks. Known "
                 "background gets one beat at most.",
        "tone": "Peer to peer. Precise, no hype.",
        "limits": {"rare_zipf": 3.0, "beat_words": 36, "terms_per_scene": 3, "terms_total": 14,
                   "min_grounding": 0.4, "scenes": [8, 12], "minutes": [8, 12]},
    },
}

ALIASES = {
    "grade7": ["middle school", "middle schooler", "junior high", "kid", "kids", "child", "children"],
    "grade12": ["high school", "high schooler", "high-school student", "senior", "teen", "teenager"],
    "newcomer": ["default", "general", "general audience", "layperson", "lay", "adult", "beginner", "public"],
    "undergrad": ["undergraduate", "3rd-year", "third-year", "university", "university student",
                  "college", "college student", "3rd-year university student",
                  "third-year university student", "3rd year university student"],
    "graduate": ["grad", "grad student", "graduate student", "expert", "researcher", "practitioner",
                 "phd", "phd student", "professional"],
}
GRADE = re.compile(r"\b(?:grade\s*(\d{1,2})|(\d{1,2})(?:st|nd|rd|th)[\s-]*grade(?:r|rs)?)\b", re.I)
UNI_YEAR = re.compile(r"\b(\d|first|second|third|fourth)[\s-]*(?:st|nd|rd|th)?[\s-]*year\b.*\b(?:universit|college|undergrad|bsc|ba\b|degree)", re.I)


def _norm(s: str) -> str:
    return re.sub(r"[\s_]+", " ", s.strip().lower())


def resolve(spec: str | None) -> dict:
    """Turn `--audience <spec>` into a full profile.

    `spec` is a preset id (grade7), a common name for one ("high school",
    "3rd-year university student", "grade 9"), or any free description
    ("ICU nurses with no statistics background"). A free description keeps the
    newcomer limits and is carried verbatim for the agents to work from.
    """
    spec = (spec or DEFAULT).strip()
    key = _norm(spec)
    preset = None
    for pid in PRESETS:
        if key in (pid, _norm(PRESETS[pid]["label"])) or key in ALIASES[pid]:
            preset = pid
    label = None
    if preset is None:
        m = GRADE.search(key)
        if m:
            n = int(m.group(1) or m.group(2))
            if 1 <= n <= 12:
                preset = "grade7" if n <= 8 else "grade12"
                if n not in (7, 12):
                    label = f"grade {n} student (limits from the {preset} preset)"
        elif UNI_YEAR.search(key):
            preset, label = "undergrad", spec
    if preset is None:
        prof = {"id": "custom", **copy.deepcopy(PRESETS[DEFAULT])}
        prof.update({
            "label": spec,
            "persona": f"a member of this audience: {spec}",
            "knows": [], "does_not_know": [],
            "math": "Decide from the description; say what you decided in storyboard.yaml `assumes:`.",
            "depth": "Decide from the description.",
            "tone": "Decide from the description.",
            "note": "Custom audience: limits are the newcomer preset's. Edit them here if this "
                    "audience needs simpler or denser language.",
        })
        return prof
    prof = {"id": preset, **copy.deepcopy(PRESETS[preset])}
    if label:
        prof["label"] = label
    return prof


def load(project: Path) -> dict:
    """The project's brief, with the audience filled in (newcomer if there is none)."""
    f = Path(project) / "brief.yaml"
    brief = (yaml.safe_load(f.read_text()) or {}) if f.exists() else {}
    aud = brief.get("audience")
    if isinstance(aud, str) or aud is None:
        aud = resolve(aud)
    else:  # hand-edited profiles may be partial: fill gaps from the preset they name
        base = resolve(aud.get("id") if aud.get("id") in PRESETS else None)
        base_limits = base["limits"]
        aud = {**base, **aud, "limits": {**base_limits, **(aud.get("limits") or {})}}
    brief["audience"] = aud
    return brief


def limits(project: Path) -> dict:
    return load(project)["audience"]["limits"]


def write(project: Path, audience: str | None = None, focus: str | None = None) -> Path:
    """Create or update brief.yaml. Only the arguments given are changed."""
    project = Path(project)
    f = project / "brief.yaml"
    brief = (yaml.safe_load(f.read_text()) or {}) if f.exists() else {}
    if audience is not None or "audience" not in brief:
        brief["audience"] = resolve(audience)
    if focus is not None:
        brief["focus"] = focus
    brief.setdefault("focus", "")
    head = ("# Who this video is for and what it covers. Agents read this; `explainer lint-story`\n"
            "# takes its limits from it. Edit freely, then re-run the storyteller.\n")
    f.write_text(head + yaml.safe_dump(brief, sort_keys=False, allow_unicode=True, width=100))
    return f


def copy_source(src_project: Path, project: Path) -> list[str]:
    """Reuse another project's fetched source and fact base (for a second audience)."""
    src_project, project = Path(src_project), Path(project)
    copied = []
    if not (src_project / "paper").is_dir():
        raise SystemExit(f"{src_project} has no paper/ folder: run `explainer fetch` there first")
    if not (project / "paper").exists():
        shutil.copytree(src_project / "paper", project / "paper")
        copied.append("paper/")
    if (src_project / "analysis.md").exists() and not (project / "analysis.md").exists():
        shutil.copyfile(src_project / "analysis.md", project / "analysis.md")
        copied.append("analysis.md")
    return copied


def describe(aud: dict) -> str:
    lim = aud["limits"]
    lines = [f"audience: {aud['id']}  ({aud['label']})",
             f"  viewer:  {aud['persona']}"]
    for k in ("knows", "does_not_know"):
        for i, x in enumerate(aud.get(k) or []):
            lines.append(f"  {(k.replace('_', ' ') + ':') if i == 0 else '':<16}{x}")
    lines += [f"  maths:   {aud['math']}", f"  depth:   {aud['depth']}", f"  tone:    {aud['tone']}",
              f"  limits:  {lim['scenes'][0]} to {lim['scenes'][1]} scenes, {lim['minutes'][0]} to "
              f"{lim['minutes'][1]} min, {lim['beat_words']} words a beat, {lim['terms_per_scene']} new "
              f"term(s) a scene, {lim['terms_total']} named terms in all"]
    if aud.get("note"):
        lines.append(f"  note:    {aud['note']}")
    return "\n".join(lines)


def list_presets() -> str:
    out = ["Audience presets (pass the id, a common name, or any description in quotes):", ""]
    for pid in PRESETS:
        lim = PRESETS[pid]["limits"]
        out.append(f"  {pid:<10}{PRESETS[pid]['label']}")
        out.append(f"  {'':<10}{lim['minutes'][0]} to {lim['minutes'][1]} min, {lim['terms_total']} named terms, "
                   f"{lim['beat_words']} words a beat")
    out += ["", f"default: {DEFAULT}. Anything else, e.g. --audience \"nurses with no statistics\", is kept",
            "as written with the newcomer limits; edit brief.yaml to adjust them."]
    return "\n".join(out)
