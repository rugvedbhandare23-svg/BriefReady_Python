"""Pure-Python rule-based analyzer for BriefReady (zero external dependencies).

Separates what a client request actually states (Confirmed), mentions vaguely
(Unclear), or omits (Missing), keeping every confirmed/unclear quote verbatim
from the original text.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import html as _html
import json
from pathlib import Path
import re
from typing import Callable, Dict, List, Optional, Tuple

MO = (
    r"jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|"
    r"jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?"
)
DY = r"mon|tues?|wed(?:nes)?|thurs?|fri|sat(?:ur)?|sun"


def _rx(pattern: str, flags: int = re.IGNORECASE) -> re.Pattern[str]:
    return re.compile(pattern, flags)


D: Dict[str, dict] = {
    "scope": {
        "l": "Pages / screens",
        "w": 5,
        "c": _rx(
            r"\b(?:\d+|one|two|three|four|five|six|seven|eight|nine|ten|single)"
            r"[- ]?(?:main |core |more |basic )?(?:pages?|screens?|sections?)\b"
            r"|\b(?:landing page|one-pager|homepage)\b"
        ),
        "v": _rx(
            r"\b(?:\d+|one|two|three|four)\s*(?:or|to|-|–)\s*\d+\s*(?:pages?|screens?|sections?)\b"
        ),
        "vq": lambda t: f"“{t}” is a range, not a fixed count. How many pages or screens should be in scope?",
        "q": "How many pages or screens do you need, and what is each one for?",
        "r": "A 3-page site and a 12-page site are priced and scheduled very differently.",
    },
    "features": {
        "l": "Features",
        "w": 5,
        "f": True,
        "q": "What must the product do on day one, and what can wait?",
        "r": "Unlisted features turn into surprise work after the quote.",
    },
    "content": {
        "l": "Content & assets",
        "w": 4,
        "c": _rx(
            r"\b(?:you|i|we|client|they)(?:['’]?ll| will| shall| can)?\s+"
            r"(?:provide|supply|send|write|handle|prepare|create|share|mail|email)\b[^.,;!?\n]*"
            r"|\b(?:photos?|pics?|images|copy|content|text|logo|designs?|wireframes?)\b"
            r"[^.,;!?\n]{0,24}\b(?:provided|supplied|written|handled)\s+by\s+(?:us|me|you|client|they)\b"
            r"|\b(?:photos?|pics?|images|copy|content|text|logo)\b"
            r"[^.,;!?\n]{0,20}\bready\b[^.,;!?\n]{0,20}\b(?:send|share|mail|email)\b"
        ),
        "v": _rx(
            r"\b(?:designs?|mockups?|logos?|photos?|pics?|images|copy|content|text|branding|wireframes?)\b"
        ),
        "sv": True,
        "vq": lambda t: f"You mention “{t}”. Who supplies it, in what form, and by when?",
        "q": "Who provides the text, images and logo, and by when?",
        "r": "Late or missing content is the most common cause of delay.",
    },
    "deadline": {
        "l": "Deadline",
        "w": 5,
        "c": _rx(
            rf"\b(?:by|before|due|until)\s+(?:the\s+)?(?:next\s+)?"
            rf"(?:(?:{DY})(?:day)?\b|\d{{1,2}}(?:st|nd|rd|th)?\s+(?:of\s+)?(?:{MO})\b"
            rf"|(?:{MO})\s+\d{{1,2}}\b|end of (?:the )?(?:week|month|{MO})\b)"
            rf"|\b(?:{MO})\s+\d{{1,2}}(?:st|nd|rd|th)?\b"
            rf"|\bin\s+(?:\d+|a|one|two|three|four|five|six)\s+(?:days?|weeks?|wks?|months?)\b"
            rf"|\bwithin\s+\d+\s+(?:days?|weeks?|wks?|months?)\b"
            rf"|\b\d{{1,2}}[/.-]\d{{1,2}}[/.-]\d{{2,4}}\b"
            rf"|(?<!share them )(?<!share it )(?<!send them )(?<!send it )\btomorrow\b"
            rf"|\bend of (?:the )?(?:week|month|{MO})\b"
        ),
        "v": _rx(
            r"\b(?:asap|as soon as possible|quickly|quick|super fast|fast|soon|"
            r"urgent(?:ly)?|immediately|right away|rush(?: job)?|"
            r"(?:eom|end of (?:the )?(?:week|month)|tomorrow)\s+or\s+(?:maybe|perhaps|later|early)[^.,;!?\n]*)\b"
        ),
        "sv": True,
        "vq": lambda t: f"What exact date does this need to be finished by? “{t}” isn’t a date.",
        "q": "What is the deadline, as a date?",
        "r": "Without a date, “soon” means something different to each side.",
    },
    "budget": {
        "l": "Budget",
        "w": 3,
        "c": _rx(
            r"[$€£₹~]\s?\d[\d,.]*\s?k?(?:\s*[-–]\s*[$€£₹]?\s?\d[\d,.]*\s?k?)?"
            r"|\b(?:usd|eur|inr|rs\.?)\s?\d[\d,.]*\s?k?\b"
            r"|\b\d[\d,.]*\s?k?\s*(?:usd|eur|inr|rs\.?|dollars|rupees)\b"
            r"|\b(?:budget|under|max|around|about)\b[^.,;\n]{0,20}?\d[\d,.]*\s?k\b"
            r"(?!\s*(?:users?|visitors?|downloads?|customers?|followers?|views?|pages?|items?))"
        ),
        "v": _rx(
            r"\b(?:cheap|affordable|low[- ]cost|reasonable|budget[- ]friendly|tight budget|"
            r"budget (?:is |kinda )?(?:tight|low|limited|small)|no crazy price)\b"
        ),
        "sv": True,
        "vq": lambda t: f"What is the budget as a number or range? “{t}” can’t be quoted against.",
        "q": "What budget range do you have in mind?",
        "r": "Scope that doesn’t fit the budget is found out too late.",
    },
    "design": {
        "l": "Look & feel",
        "w": 3,
        "c": _rx(
            r"\b(?:like|similar to|inspired by)\s+(?:the\s+)?[\w-]+\.[a-z]{2,}\b"
            r"|\b(?:brand colou?rs?|brand palette|colou?r palette|style ?guide|brand guidelines|figma)\b"
            r"|#[0-9a-f]{6}\b"
        ),
        "v": _rx(
            r"\b(?:modern|clean|sleek|minimal(?:ist)?|nice|beautiful|professional|attractive|"
            r"stylish|fresh|cool|simple|elegant|premium|user[- ]friendly|intuitive|polished|eye[- ]catching)\b"
            r"|\b(?:like|similar to|inspired by)\s+(?!a\b|an\b|the\b|this\b|that\b)[\w-]+"
        ),
        "vq": lambda t: (
            f"“{t}” is a reference. Which parts should be copied: look, features or flow?"
            if re.match(r"^(like|similar|inspired)", t, re.IGNORECASE)
            else f"“{t}” means different things to different people. Can you share two or three sites you like, or your brand colours?"
        ),
        "q": "Do you have brand colours, a logo or example sites we should follow?",
        "r": "Taste can’t be inferred, and redesign rounds are costly.",
    },
    "platform": {
        "l": "Platform / tech",
        "w": 3,
        "c": _rx(
            r"\b(?:wordpress|shopify|wix|squarespace|webflow|react|next\.?js|vue|angular|"
            r"laravel|django|flutter|react native|html|ios|android|mobile app|web ?app|woocommerce)\b"
        ),
        "q": "Is there a platform or tech stack you need, or may I choose?",
        "r": "The platform decides cost, hosting and who can edit the site later.",
    },
    "audience": {
        "l": "Audience",
        "w": 3,
        "c": _rx(
            r"\b(?:for|target(?:ing)?|aimed at|audience(?: is)?)\s+"
            r"(?:our |my |the |local |young |small )?"
            r"(?:customers|clients|students|users|visitors|patients|parents|families|"
            r"members|shoppers|developers|businesses|tourists|teachers|volunteers)\b[^.;\n]*"
            r"|\b(?:volunteers|members|customers|clients|students|patients|parents)\b[^.;\n]{0,20}\bwill use it\b"
        ),
        "q": "Who will use it, and what should they be able to do?",
        "r": "Design and features should follow the real user.",
    },
    "done": {
        "l": "Definition of done",
        "w": 4,
        "c": _rx(
            r"\b(?:done when|complete when|accepted when|acceptance criteria|sign[- ]?off|"
            r"definition of done|success (?:means|is))\b[^.;\n]*"
        ),
        "q": "What must be true for you to call this finished and accepted?",
        "r": "Without it, “finished” can be argued forever.",
    },
    "revisions": {
        "l": "Revisions",
        "w": 2,
        "c": _rx(
            r"\b(?:\d+|one|two|three|four|unlimited)\s+(?:rounds? of\s+)?(?:revisions?|edits?|rounds?)\b"
        ),
        "q": "How many rounds of revisions are included?",
        "r": "Open-ended changes quietly erase the margin.",
    },
    "hosting": {
        "l": "Hosting & domain",
        "w": 2,
        "c": _rx(
            r"\b(?:i|we|you|client)(?:['’]?ll| will)?\s+(?:already\s+)?"
            r"(?:have|own|got|will buy|will provide|buy|provide|deploy on)\s+"
            r"(?:a |the |our |my )?(?:own\s+)?(?:domain|hosting)(?:\s+sorted)?\b[^.;\n]*"
            r"|\balready\s+(?:have|own)\s+(?:a |the |our |my )?(?:domain|hosting)\b"
            r"|\b(?:domain|hosting)\s+(?:is\s+)?(?:already\s+)?(?:bought|owned|sorted|handled|set ?up)"
            r"(?:\s+by\s+(?:us|me|client))?\b"
        ),
        "v": _rx(r"\b(?:hosting|domain|deploy(?:ed|ment)?)\b"),
        "sv": True,
        "vq": lambda t: f"You mention “{t}”. Who sets it up and who pays?",
        "q": "Who provides and pays for the domain and hosting?",
        "r": "Launch day stalls if nobody owns this.",
    },
    "payment": {
        "l": "Payment terms",
        "w": 2,
        "c": _rx(
            r"\b(?:\d+\s?%|half)\s*(?:upfront|advance|deposit)"
            r"|\b(?:upfront|deposit|milestones?|hourly|fixed[- ]price)\b"
        ),
        "q": "How and when will payment be made (deposit, milestones)?",
        "r": "Agreeing terms first avoids awkward chasing later.",
    },
    "other": {"l": "Other unclear wording", "w": 1},
}

CORE_DIMS: List[str] = [k for k in D if k != "other"]

FE: List[Tuple[str, str]] = [
    (r"login|sign[- ]?up|user accounts?|authentication", "User accounts"),
    (r"payments?|checkout|stripe(?!\.[a-z]{2,})|paypal|cart|online store|e-?commerce|online order(?:ing|s)?", "Payments / ordering"),
    (r"booking|appointments?|reservations?|scheduling", "Booking"),
    (r"blog|news section", "Blog"),
    (r"contact form|contact us|enquiry form", "Contact form"),
    (r"cms|admin (?:panel|dashboard)", "Admin / CMS"),
    (r"search", "Search"),
    (r"dashboard|analytics", "Dashboard"),
    (r"multi[- ]?lingual|translations?", "Multiple languages"),
    (r"newsletter|mailing list", "Newsletter signup"),
    (r"seo", "SEO"),
    (r"gallery|portfolio", "Gallery / portfolio"),
    (r"live chat|chatbot", "Chat"),
    (r"animations?", "Animations"),
    (r"responsive|mobile[- ]friendly", "Responsive layout"),
    (r"menu", "Menu page"),
]

# Second word list: informal and mixed-language (Hinglish) phrases marked Confirmed or Unclear.
HINGLISH: List[dict] = [
    {
        "d": "scope",
        "s": "unclear",
        "re": _rx(r"\b(?:do\s*[- ]?teen|ek\s*[- ]?do|thoda\s+bahut|kuch)\s+(?:pages?|screens?)\b"),
        "q": lambda t: f"“{t}” is approximate. How many exact pages or screens do you need?",
    },
    {
        "d": "scope",
        "s": "confirmed",
        "re": _rx(r"\b(?:ek|do|teen|chaar|char|paanch|panch|chhe|saat|aath)\s+(?:pages?|screens?|landing\s+page)\b"),
    },
    {
        "d": "content",
        "s": "confirmed",
        "re": _rx(
            r"\b(?:photos?|pics?|logo|content|copy|text|images?)\b[^.;\n]{0,24}"
            r"\b(?:main|mein|hum|client)?\s*(?:bhej\s+dunga|bhejunga|bhej\s+denge|denge|dunga|share\s+kar\s+dunga|likh\s+dena)\b"
        ),
    },
    {
        "d": "deadline",
        "s": "confirmed",
        "re": _rx(
            rf"\b(?:(?:next|this)\s+(?:week|month|{DY}(?:day)?)|kal|parso|aaj|mahine ke end|"
            rf"(?:is\s+)?month\s+end|(?:\d{{1,2}}(?:st|nd|rd|th)?\s+)?(?:{MO})(?:\s+\d{{1,2}})?|"
            rf"(?:\d+|a|one|two|three|four|five|six|ek|do|teen)\s+(?:days?|weeks?|wks?|months?|din|haft[ea]))\s+tak\b"
            rf"|\b(?:\d+|ek|do|teen|chaar)\s+(?:days?|weeks?|wks?|months?|din|haft[ea])\s+ke\s+andar\b"
        ),
    },
    {
        "d": "deadline",
        "s": "unclear",
        "re": _rx(r"\b(?:asap\s+bhai|thoda\s+(?:jaldi|fast|urgent)|jaldi(?:\s+se|\s+hi)?|fatafat|turant|abhi\s+ke\s+abhi|jitna\s+jaldi)\b"),
    },
    {
        "d": "budget",
        "s": "confirmed",
        "re": _rx(
            r"\b\d[\d,.]*\s?k(?:\s*[-–]\s*\d[\d,.]*\s?k)?\s*(?:ke\s+(?:around|aaspas|beech|andar)|tak|fixed|budget)\b"
            r"|\b\d[\d,.]*\s?(?:hazaar|hazar|lakh|lac)\b"
            r"|\bbudget\s+(?:around\s+)?\d[\d,.]*\s?k(?:\s*[-–]\s*\d[\d,.]*\s?k)?\b"
        ),
    },
    {
        "d": "budget",
        "s": "unclear",
        "re": _rx(
            r"\b(?:budget\s+(?:kam|tight|low|limited|chhota)\s*(?:hai)?|kam\s+budget|sasta|"
            r"zyada\s+(?:mehenga|mahanga|kharcha)\s*(?:mat|nahi|na)?|bina\s+zyada\s+kharche)\b"
        ),
    },
    {
        "d": "design",
        "s": "confirmed",
        "re": _rx(r"\b[\w-]+\.[a-z]{2,}\s+(?:jaisa|jaise|type|ki\s+tarah)\b"),
    },
    {
        "d": "design",
        "s": "unclear",
        "re": _rx(r"\b(?:kuch\s+aisa|mast|badhiya|accha|achha|sundar|badiya|attractive\s+sa|simple\s+sa|clean\s+sa)\b|\b[\w-]+\s+jaisa\b"),
    },
    {
        "d": "audience",
        "s": "confirmed",
        "re": _rx(
            r"\b(?:customers|clients|students|users|patients|parents|members|shoppers|ladies|bachhon|teachers|tourists)"
            r"\s+(?:ke\s+liye|k\s+liye)\b"
        ),
    },
    {
        "d": "revisions",
        "s": "confirmed",
        "re": _rx(r"\b\d+\s*(?:baar|bar|rounds?)\s+(?:changes?|edits?|revisions?)\b"),
    },
    {
        "d": "hosting",
        "s": "confirmed",
        "re": _rx(r"\b(?:domain|hosting)\s+(?:mere|hamare|apne|client\s+ke)\s+paas\s+(?:hai|h)\b"),
    },
    {
        "d": "payment",
        "s": "confirmed",
        "re": _rx(r"\b(?:half|aadha|adha|\d+\s?%)\s+(?:advance|upfront)(?:\s+de\s+dunga)?\b|\badvance\s+de\s+dunga\b"),
    },
    {
        "d": "other",
        "s": "unclear",
        "re": _rx(r"\b(?:wagaira|vagaira|waghera|baad\s+mein|thoda|kuch|dekh\s+lena|dekhte\s+hain|etc\s+wagaira)\b"),
    },
]

VAGUE_OTHER_RE = _rx(
    r"\b(?:etc\b\.?|(?:and so on|a few|some|several|many|a lot of|stuff|things|maybe|probably|somehow|whatever|later|somewhere)\b)"
)
PROJECT_TYPE_RE = _rx(
    r"\b(?:web ?site|landing page|web app|mobile app|app|online store|portfolio|logo|dashboard|e-?commerce|blog|game|chatbot|plugin)\b"
)

SAMPLES: List[Tuple[str, str]] = [
    ("One-liner", "Build a modern website quickly"),
    (
        "Detailed",
        "Hi! I run a bakery in Pune. We need a 5-page website (home, menu, about, gallery, contact) "
        "with online ordering and a contact form, ready by 20 March. I’ll send the photos and logo, "
        "you write the copy. Budget around ₹40,000. Something clean, like ruchi.in. WordPress is fine. "
        "2 rounds of revisions.",
    ),
    (
        "Messy chat",
        "hey can u build me an app like uber for dog walkers?? needs to be simple n fast, i have some "
        "designs somewhere, launch asap. budget is tight. maybe also a website later etc",
    ),
    (
        "Hinglish",
        "ASAP bhai ek landing page chahiye next week tak. 20k ke around budget hai. "
        "Kuch aisa banana jo mast aur simple lage. Photo aur logo main bhej dunga, copy tum likh dena. "
        "Domain mere paas hai.",
    ),
]

STATUS_LABELS = {"confirmed": "Confirmed", "unclear": "Unclear", "missing": "Missing"}

# Recorded baseline accuracy from the original unmodified JS analyzer on the same 40 requests.
BASELINE_BENCHMARK = {
    "overall": 87.9,
    "english": 91.9,
    "hinglish": 75.8,
    "vague": 100.0,
    "detailed": 90.8,
    "messy": 85.0,
}


def esc(text: str) -> str:
    return _html.escape(str(text), quote=True)


@dataclass
class Finding:
    id: str
    dim: str
    status: str  # confirmed | unclear | missing
    quote: str
    idx: Optional[int]
    label: str
    q: str = ""


@dataclass
class Question:
    id: str
    dim: str
    text: str
    quote: str
    why: str
    w: int
    ms: int  # 1 if missing, 0 if unclear


@dataclass
class BriefState:
    src: str = ""
    findings: List[Finding] = field(default_factory=list)
    questions: List[Question] = field(default_factory=list)
    answers: Dict[str, str] = field(default_factory=dict)
    edits: Dict[str, str] = field(default_factory=dict)
    project_type: str = "Project"

    def dim_questions(self, dim: str) -> List[Question]:
        return [q for q in self.questions if q.dim == dim]

    def dim_answered(self, dim: str) -> List[Question]:
        return [q for q in self.dim_questions(dim) if self.answers.get(q.id, "").strip()]

    def dim_score(self, dim: str) -> float:
        fs = [f for f in self.findings if f.dim == dim]
        conf = any(f.status == "confirmed" for f in fs)
        unc = any(f.status == "unclear" for f in fs)
        qs = self.dim_questions(dim)
        ans = self.dim_answered(dim)
        if qs and len(ans) == len(qs):
            return 1.0
        base = 1.0 if (conf and not unc) else (0.6 if conf else (0.25 if unc else 0.0))
        if ans:
            base = max(base, 0.6)
        return base

    def readiness(self) -> int:
        tot = sum(D[k]["w"] for k in CORE_DIMS)
        got = sum(D[k]["w"] * self.dim_score(k) for k in CORE_DIMS)
        return round(got / tot * 100) if tot else 0

    def verdict(self) -> str:
        p = self.readiness()
        if p < 50:
            return "Not ready to quote. Key decisions are open."
        if p < 80:
            return "Quote with caveats. A few decisions are still open."
        return "Ready to quote."

    def provenance(self) -> Tuple[int, int]:
        qf = [f for f in self.findings if f.quote]
        ok = sum(1 for f in qf if f.quote in self.src)
        return ok, len(qf)

    def value_for(self, dim: str) -> dict:
        parts = list(
            dict.fromkeys(
                f"“{f.quote}”" for f in self.findings if f.dim == dim and f.status == "confirmed"
            )
        )
        ans = [f"{self.answers[q.id].strip()} (client answer)" for q in self.dim_answered(dim)]
        all_parts = parts + ans
        hints = [f"“{f.quote}”" for f in self.findings if f.dim == dim and f.status == "unclear"]
        hint_text = (
            f"Request says {', '.join(hints)}, which is not specific enough."
            if (hints and not ans)
            else ""
        )
        return {
            "text": "; ".join(all_parts) if all_parts else "To be confirmed",
            "ok": bool(all_parts),
            "hint": hint_text,
        }

    def field_value(self, dim: str) -> str:
        key = f"f:{dim}"
        return self.edits[key] if key in self.edits else self.value_for(dim)["text"]

    def checklist(self) -> str:
        lines: List[str] = []
        feat_conf = [f for f in self.findings if f.dim == "features" and f.status == "confirmed"]
        for f in feat_conf:
            lines.append(f"- [ ] {f.label}: “{f.quote}”")
        for k in ("scope", "platform", "content", "deadline", "design", "revisions"):
            v = self.value_for(k)
            if v["ok"]:
                lines.append(f"- [ ] {D[k]['l']}: {v['text']}")
            else:
                lines.append(f"- [ ] To be confirmed: {D[k]['l'].lower()}")
        if not feat_conf:
            lines.append("- [ ] To be confirmed: features")
        v_done = self.value_for("done")
        lines.append(
            f"- [ ] Done when: {v_done['text']}"
            if v_done["ok"]
            else "- [ ] To be confirmed: definition of done"
        )
        return "\n".join(lines)

    def checklist_value(self) -> str:
        return self.edits["cl"] if "cl" in self.edits else self.checklist()

    def brief_md(self) -> str:
        details = "\n".join(f"- **{D[k]['l']}:** {self.field_value(k)}" for k in CORE_DIMS)
        orig = "\n".join(f"> {line}" for line in self.src.splitlines())
        return (
            f"# Project brief: {self.project_type}\n\n"
            f"Draft from the client’s pasted request. Items marked To be confirmed have not been agreed.\n\n"
            f"## Details\n{details}\n\n"
            f"## Deliverables checklist\n{self.checklist_value()}\n\n"
            f"## Original request\n{orig}\n"
        )

    def questions_message(self) -> str:
        body = "\n".join(f"{i + 1}. {q.text}" for i, q in enumerate(self.questions))
        return (
            "Hi, thanks for sending this over. Before I start, I need to confirm a few things "
            "so we both expect the same result:\n\n"
            f"{body}\n\n"
            "Once I have these I can send a clear scope and quote."
        )

    def pred_status(self, dim: str) -> str:
        if any(f.dim == dim and f.status == "confirmed" for f in self.findings):
            return "confirmed"
        if any(f.dim == dim and f.status == "unclear" for f in self.findings):
            return "unclear"
        return "missing"


def analyze(text: str) -> BriefState:
    state = BriefState(src=text)
    findings = state.findings
    counter = 0

    def add(dim: str, status: str, raw: str, idx: Optional[int], label: str = "", q: str = "") -> bool:
        nonlocal counter
        quote = re.sub(r"[.,;:]+$", "", raw.strip())[:90]
        start = idx
        if idx is not None:
            lead = len(raw) - len(raw.lstrip())
            start = idx + lead
            for f in findings:
                if f.idx is not None and start < f.idx + len(f.quote) and f.idx < start + len(quote):
                    return False
        counter += 1
        findings.append(
            Finding(
                id=f"f{counter}",
                dim=dim,
                status=status,
                quote="" if status == "missing" else quote,
                idx=start,
                label=label or D[dim]["l"],
                q=q,
            )
        )
        return True

    for k in CORE_DIMS:
        d = D[k]
        found = False
        unc = False
        h_conf = [h for h in HINGLISH if h["d"] == k and h["s"] == "confirmed"]
        h_unc = [h for h in HINGLISH if h["d"] == k and h["s"] == "unclear"]

        if k == "scope":
            for h in h_unc:
                for m in h["re"].finditer(text):
                    qfn: Callable[[str], str] = h.get("q") or d["vq"]
                    if add(k, "unclear", m.group(0), m.start(), q=qfn(m.group(0).strip())):
                        unc = True
            if "v" in d:
                for m in d["v"].finditer(text):
                    if add(k, "unclear", m.group(0), m.start(), q=d["vq"](m.group(0).strip())):
                        unc = True

        if d.get("f"):
            for pat, lb in FE:
                m = re.search(rf"\b(?:{pat})\b", text, re.IGNORECASE)
                if m:
                    add(k, "confirmed", m.group(0), m.start(), label=lb)
                    found = True

        if "c" in d:
            for m in d["c"].finditer(text):
                if add(k, "confirmed", m.group(0), m.start()):
                    found = True

        for h in h_conf:
            for m in h["re"].finditer(text):
                if add(k, "confirmed", m.group(0), m.start()):
                    found = True

        if k != "scope" and not (d.get("sv") and found):
            if "v" in d:
                for m in d["v"].finditer(text):
                    if add(k, "unclear", m.group(0), m.start(), q=d["vq"](m.group(0).strip())):
                        unc = True
            for h in h_unc:
                for m in h["re"].finditer(text):
                    qfn = h.get("q") or d["vq"]
                    if add(k, "unclear", m.group(0), m.start(), q=qfn(m.group(0).strip())):
                        unc = True

        if not found and not unc:
            add(k, "missing", "", None, q=d["q"])

    other_count = 0
    for m in VAGUE_OTHER_RE.finditer(text):
        if other_count >= 6:
            break
        if add(
            "other",
            "unclear",
            m.group(0),
            m.start(),
            q=f"What exactly does “{m.group(0).strip()}” include? Please list the items.",
        ):
            other_count += 1

    for h in HINGLISH:
        if h["d"] != "other":
            continue
        for m in h["re"].finditer(text):
            if other_count >= 6:
                break
            if add(
                "other",
                "unclear",
                m.group(0),
                m.start(),
                q=f"What exactly does “{m.group(0).strip()}” include? Please list the items.",
            ):
                other_count += 1

    mt = PROJECT_TYPE_RE.search(text)
    if mt:
        raw_t = mt.group(0)
        state.project_type = raw_t[0].upper() + raw_t[1:].lower()

    seen = set()
    qs: List[Question] = []
    for f in findings:
        if f.status == "confirmed":
            continue
        q_text = D[f.dim]["q"] if f.status == "missing" else f.q
        if q_text in seen:
            continue
        seen.add(q_text)
        qs.append(
            Question(
                id=f"q{len(qs)}",
                dim=f.dim,
                text=q_text,
                quote=f.quote,
                why=D[f.dim]["r"] if f.status == "missing" else "",
                w=D[f.dim]["w"],
                ms=1 if f.status == "missing" else 0,
            )
        )
    qs.sort(key=lambda x: (-x.w, -x.ms))
    qs = qs[:8]
    for i, q in enumerate(qs):
        q.id = f"q{i}"
    state.questions = qs
    return state


def build_answer_sheet_txt(state: BriefState) -> str:
    """Pure plain-text answer sheet ready to send via WhatsApp, email, or file."""
    lines = [
        f"BRIEFREADY — QUESTIONS FOR YOUR {state.project_type.upper()}",
        "=" * 54,
        "Please reply right after each A# line (leave unsure items blank).",
        "",
    ]
    for i, q in enumerate(state.questions, start=1):
        pri = "High" if q.w >= 4 else ("Medium" if q.w >= 3 else "Low")
        lines.append(f"Q{i} [{pri}]: {q.text}")
        if q.quote:
            lines.append(f"   (You wrote: “{q.quote}”)")
        elif q.why:
            lines.append(f"   (Why it matters: {q.why})")
        lines.append(f"A{i}: ")
        lines.append("")
    return "\n".join(lines)


def build_answer_sheet_html(state: BriefState) -> str:
    """Single self-contained, offline, printable HTML form with Copy my answers."""
    rows = []
    for i, q in enumerate(state.questions, start=1):
        pri = "High" if q.w >= 4 else ("Medium" if q.w >= 3 else "Low")
        cls = "hi" if q.w >= 4 else ("md" if q.w >= 3 else "lo")
        note = f"You wrote: “{esc(q.quote)}”" if q.quote else esc(q.why)
        rows.append(
            f'<div class="item"><label for="a{i}"><span class="num">{i}.</span> {esc(q.text)} '
            f'<span class="pill {cls}">{pri}</span></label><div class="note">{note}</div>'
            f'<textarea id="a{i}" data-idx="{i}" data-q="{esc(q.text)}" rows="2" '
            f'placeholder="Type your answer here…"></textarea></div>'
        )
    excerpt = state.src.strip()[:1200]
    ell = "…" if len(state.src) > 1200 else ""
    det = (
        f'<details><summary>View original request</summary><blockquote>{esc(excerpt)}{ell}</blockquote></details>'
        if excerpt
        else ""
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Project questions — {esc(state.project_type)}</title>
<style>
:root{{--bg:#eef1f5;--panel:#fff;--ink:#16202e;--mute:#5b687a;--line:#d6dce5;--btn:#1f3a5f;--ok:#14795a;--okbg:#d8f0e6;--hi:#b3392f;--hibg:#f9dcd8;--md:#9a5f00;--mdbg:#fbe9c4}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}}
.w{{max-width:720px;margin:0 auto;padding:24px 16px 48px}}
.card{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:18px;margin-bottom:14px}}
h1{{font:600 28px/1.2 Georgia,serif;margin:0 0 6px}}
.sub{{color:var(--mute);margin:0 0 12px;font-size:15px}}
.item{{border:1px solid var(--line);border-radius:8px;padding:12px;margin:10px 0;background:var(--panel)}}
label{{display:block;font-weight:600;margin-bottom:3px}}
.note{{color:var(--mute);font-size:14px;margin-bottom:8px}}
.pill{{display:inline-block;font-size:11px;font-weight:700;border-radius:99px;padding:1px 8px;vertical-align:middle;margin-left:4px}}
.pill.hi{{background:var(--hibg);color:var(--hi)}}.pill.md{{background:var(--mdbg);color:var(--md)}}.pill.lo{{background:var(--okbg);color:var(--ok)}}
textarea{{width:100%;font:inherit;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:9px 10px;resize:vertical}}
.row{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:12px}}
button{{font:600 14px system-ui,sans-serif;border-radius:8px;padding:10px 16px;cursor:pointer;border:1px solid var(--btn);background:var(--btn);color:#fff}}
button.g{{background:transparent;color:var(--ink);border-color:var(--line)}}
.msg{{font-size:14px;color:var(--ok);font-weight:600}}
details{{font-size:14px;color:var(--mute)}}details blockquote{{margin:8px 0 0;padding:8px 12px;border-left:3px solid var(--line);white-space:pre-wrap}}
#outbox{{margin-top:10px;font-size:13px;background:var(--bg)}}.hide{{display:none}}
@media print{{body{{background:#fff}}.w{{padding:0}}.card{{border:none;padding:0}}.noprint{{display:none!important}}textarea{{background:#fff;border:1px solid #999;min-height:54px}}.item{{break-inside:avoid}}}}
</style>
</head>
<body>
<div class="w">
<div class="card">
<h1>Questions for your {esc(state.project_type.lower())}</h1>
<p class="sub">Fill in what you know below (leave anything unsure blank), then click <strong>Copy my answers</strong> and paste the reply back in chat or email.</p>
{det}
</div>
<form id="f">
{"".join(rows)}
<div class="card noprint">
<div class="row" style="margin-top:0">
<button type="button" id="copyBtn">Copy my answers</button>
<button type="button" class="g" onclick="window.print()">Print / Save PDF</button>
<span id="msg" class="msg" role="status" aria-live="polite"></span>
</div>
<textarea id="outbox" class="hide" readonly rows="8"></textarea>
</div>
</form>
</div>
<script>
const build=()=>{{const lines=[];document.querySelectorAll('textarea[data-idx]').forEach(t=>{{const v=t.value.trim();if(v){{lines.push('Q'+t.dataset.idx+': '+t.dataset.q+'\\nA'+t.dataset.idx+': '+v)}}}});return lines.join('\\n\\n')}};
document.getElementById('copyBtn').onclick=async()=>{{
 const txt=build(),msg=document.getElementById('msg'),box=document.getElementById('outbox');
 if(!txt){{msg.textContent='Fill in at least one answer first.';return}}
 box.value=txt;box.classList.remove('hide');
 try{{await navigator.clipboard.writeText(txt);msg.textContent='Copied! Paste this back into chat or email.'}}
 catch(e){{box.select();try{{document.execCommand('copy');msg.textContent='Copied! Paste this back into chat or email.'}}catch(_){{msg.textContent='Select and copy the box below.'}}}}
}};
</script>
</body>
</html>"""


def parse_client_answers(state: BriefState, raw: str) -> int:
    """Map Q#/A# replies or numbered list items back onto state.questions."""
    text = (raw or "").replace("\r\n", "\n").strip()
    if not text or not state.questions:
        return 0
    mapped = 0
    qa_re = re.compile(
        r"(?:^|\n)\s*A\s*(\d+)\s*[:.)]\s*([\s\S]*?)(?=(?:\n\s*(?:Q|A)\s*\d+\s*[:.)])|$)",
        re.IGNORECASE,
    )
    matches = list(qa_re.finditer(text))
    if matches:
        for m in matches:
            idx = int(m.group(1)) - 1
            val = m.group(2).strip()
            if 0 <= idx < len(state.questions) and val:
                state.answers[state.questions[idx].id] = val
                mapped += 1
    else:
        num_re = re.compile(r"(?:^|\n)\s*(\d+)\s*[.):]\s*([\s\S]*?)(?=(?:\n\s*\d+\s*[.):])|$)")
        for m in num_re.finditer(text):
            idx = int(m.group(1)) - 1
            val = m.group(2).strip()
            if 0 <= idx < len(state.questions) and val:
                state.answers[state.questions[idx].id] = val
                mapped += 1
    if mapped > 0:
        state.edits.pop("cl", None)
    return mapped


def evaluate_dataset(dataset_path: Optional[Path] = None) -> dict:
    """Run analyzer over tests/labelled.json and return full accuracy metrics."""
    if dataset_path is None:
        dataset_path = Path(__file__).resolve().parent / "tests" / "labelled.json"
    dataset = json.loads(Path(dataset_path).read_text(encoding="utf-8"))
    stats = ("confirmed", "unclear", "missing")
    total = 0
    correct = 0
    prov_bad = 0
    by_cat: Dict[str, dict] = {}
    by_dim: Dict[str, dict] = {d: {"ok": 0, "n": 0} for d in CORE_DIMS}
    confusion: Dict[str, Dict[str, int]] = {e: {p: 0 for p in stats} for e in stats}
    misses: List[dict] = []

    for item in dataset:
        st = analyze(item["text"])
        ok_q, tot_q = st.provenance()
        prov_bad += tot_q - ok_q
        cat = item["category"]
        by_cat.setdefault(cat, {"ok": 0, "n": 0, "reqs": 0})
        by_cat[cat]["reqs"] += 1
        for d in CORE_DIMS:
            exp = item["labels"][d]
            got = st.pred_status(d)
            total += 1
            by_cat[cat]["n"] += 1
            by_dim[d]["n"] += 1
            confusion[exp][got] += 1
            if got == exp:
                correct += 1
                by_cat[cat]["ok"] += 1
                by_dim[d]["ok"] += 1
            else:
                misses.append(
                    {
                        "id": item["id"],
                        "cat": cat,
                        "dim": d,
                        "exp": exp,
                        "got": got,
                        "text": item["text"],
                        "quotes": [f"{f.status}:{f.quote or '(none)'}" for f in st.findings if f.dim == d],
                    }
                )

    eng_n = sum(v["n"] for c, v in by_cat.items() if c != "hinglish")
    eng_ok = sum(v["ok"] for c, v in by_cat.items() if c != "hinglish")
    eng_reqs = sum(v["reqs"] for c, v in by_cat.items() if c != "hinglish")

    return {
        "requests": len(dataset),
        "total": total,
        "correct": correct,
        "accuracy": (correct / total * 100.0) if total else 0.0,
        "eng_reqs": eng_reqs,
        "eng_ok": eng_ok,
        "eng_n": eng_n,
        "eng_accuracy": (eng_ok / eng_n * 100.0) if eng_n else 0.0,
        "by_cat": by_cat,
        "by_dim": by_dim,
        "confusion": confusion,
        "prov_bad": prov_bad,
        "misses": misses,
    }
