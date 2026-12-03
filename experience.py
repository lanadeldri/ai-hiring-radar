"""
Read the years of experience a job asks for.

    years_required(description, title) -> (years or None, estimated)

From the description: phrases like "5+ years of experience", "3-5 years building ...", "at least four
years", "minimum of 2 years". A range counts as its lower end. When the description lists required and
preferred qualifications, only the required part is read, and the highest number there wins ("5+ years
of software experience, 2+ with Python" -> 5). Numbers about the company ("over the past 3 years we've
grown", "founded 10 years ago") are ignored.

When the description states no number, the title's level gives an estimate (estimated=True):
intern / new grad / junior / entry -> 0, senior -> 5, staff -> 8, principal / distinguished -> 10.
"""
import re

WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
         "nine": 9, "ten": 10, "twelve": 12, "fifteen": 15}
NUM = r"(\d{1,2}(?:\.\d)?|" + "|".join(WORDS) + r")"
YEARS_RE = re.compile(
    NUM + r"\s*\+?\s*(?:plus\s*)?(?:(?:-|–|—|to|or)\s*" + NUM + r"\s*\+?\s*)?(?:\(\s*\w+\s*\)\s*)?\+?\s*(?:years?|yrs?)\b",
    re.I)
# what comes right after "N years": it has to be about the candidate's experience
AFTER_OK = re.compile(r"^\W{0,3}(?:of|in|with|working|building|as|at|on|doing|developing|designing|shipping|leading|"
                      r"managing|running|writing|professional|industry|relevant|hands[- ]on|full[- ]time|post|"
                      r"experience|exp\b|software|engineering|product|programming|coding|technical|work|"
                      r"related|direct|practical|progressive|prior|combined|total|minimum|\+|\)|,)", re.I)
BEFORE_OK = re.compile(r"(?:minimum(?: of)?|at least|requires?|required|must have|bring|have|having|with|"
                       r"you(?:'ve| have)|over|more than|\d+\+?)\s*$", re.I)
BEFORE_BAD = re.compile(r"(?:past|last|next|first|ago|within|every|for the|in the|founded|since|over the (?:past|last|next))\s*$", re.I)
AFTER_BAD = re.compile(r"^\W{0,3}(?:old|ago|of (?:runway|growth|operation|history|existence)|in business|warranty|"
                       r"vesting|cliff|from now|later|running|straight|in a row)", re.I)
NOT_EXPERIENCE = re.compile(r"\bvest|\bcliff\b|\brunway\b|\bequity\b|\bwarranty\b|\bcontract term", re.I)
PREFERRED = re.compile(r"^\s*(?:#+\s*)?(?:preferred|nice[- ]to[- ]haves?|bonus(?: points)?|pluses|plus(?:es)?\b|"
                       r"ideal(?:ly)?|it'?s a plus|extra credit|strong candidates may also|you might also|"
                       r"what would make you stand out|desired|good to have)", re.I | re.M)


def _num(x):
    if not x:
        return None
    x = x.lower()
    return float(x) if x[0].isdigit() else WORDS.get(x)


def from_text(text):
    """Highest required years mentioned in the text, or None."""
    if not text:
        return None
    found = []
    for m in YEARS_RE.finditer(text):
        lo = _num(m.group(1))
        before, after = text[max(0, m.start() - 40):m.start()], text[m.end():m.end() + 60]
        before = re.split(r"[.!?;\n]\s|\n", before)[-1]          # stay inside this sentence
        after = re.split(r"[.!?;]\s|\n", after)[0]
        if lo is None or BEFORE_BAD.search(before) or AFTER_BAD.search(after) or NOT_EXPERIENCE.search(before + " " + after):
            continue
        if not (AFTER_OK.search(after) or BEFORE_OK.search(before)):
            continue
        if 0 <= lo <= 20:
            found.append(lo)
    return int(max(found)) if found else None


def from_title(title):
    t = (title or "").lower()
    if re.search(r"\b(intern(ship)?|new[- ]grad(uate)?|graduate|junior|jr\.?|entry[- ]level|apprentice|early[- ]career)\b", t):
        return 0
    if re.search(r"\b(principal|distinguished|fellow)\b", t):
        return 10
    if re.search(r"\bstaff\b", t):
        return 8
    if re.search(r"\b(senior|sr\.?)\b", t):
        return 5
    return None


def years_required(description, title=""):
    text = description or ""
    cut = PREFERRED.search(text)
    required = text[:cut.start()] if cut else text
    y = from_text(required)
    if y is None and cut:
        y = from_text(text)          # only the preferred section mentions years: still the best signal
    if y is not None:
        return y, False
    t = from_title(title)
    return (t, True) if t is not None else (None, False)
