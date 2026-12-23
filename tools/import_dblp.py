"""Write the programme files of the ICML atlas from dblp.

ICML is the International Conference on Machine Learning. It grew out of the Machine Learning Workshops: 1980, 1983, 1985,
1987, and every year since 1988; the counting never stopped, so ICML 2026 is the 43rd.

The papers are not copied by hand: they come from dblp, which lists every paper with its authors and
gives every author a *dblp person id* ("pid"). Two people with the same name have different pids
(dblp prints them "Wei Zhang 0015", "Wei Zhang 0001"), so the pid tells people apart better than the name.

Input files (made once; the first one is not kept in this repository):
  --dblp   one line per dblp record (https://dblp.org/xml/), TAB-separated: year, dblp key, dblp type, title,
           authors, pages, link, crossref (the dblp key of the book). Authors are "Name#pid" joined by ";".
           Records of conf/icml/ (https://dblp.org/db/conf/icml/).
  data/sources/extra-icml.tsv   the same columns: works that dblp lacks (1985, 1987, 2026 and a few single papers), or lists
           with a wrong title or author. From the official proceedings https://proceedings.mlr.press/ and from the records of
           the publishers in https://www.crossref.org/.
           An author is joined to a dblp person when dblp lists the same paper (for example its arXiv version), or
           when only one dblp person has this name, or only one of them wrote with a co-author of the paper;
           otherwise the pid is empty and the name is shown as printed.

The year of a paper is the year of the conference.
Which books are ICML itself: conf/icml/<year>, and conf/icml/2025p (the Position Paper Track of 2025). The position papers of
2024 and 2026 are known by their titles, which must begin with "Position:".
All other books conf/icml/<year><name> hold workshops held with ICML, which are atlases of their own.

Run:  python3 tools/import_dblp.py --dblp dblp-icml.tsv
It writes data/programs/icml<year>.txt and the dblp ids of all people at the end of data/people.yaml.

How a person is written in a programme file: "Wei Zhang {Wei Zhang Dblpgcxccffyfb}".
The page shows the name as dblp prints it, without the number ("Wei Zhang").
The part in braces is the person's id: the name plus the dblp pid written in letters
(digits 0-9 -> a-j, "/" -> x, "-" -> y). So every dblp person is exactly one circle.
"""
import argparse
import collections
import html
import pathlib
import re

from atlas_lib import DATA, PROGRAMS, config, name_key, title_key

MARK = "# dblp ids, written by tools/import_dblp.py (do not edit by hand below this line)"
CONF = config()["id"]
SUFFIX = re.compile(r"\s+\d{4}$")          # dblp homonym number: "Wei Zhang 0015"
BOOK = re.compile(r"^conf/icml/(\d{4})(p?)$")
FRONT = re.compile(r"^(foreword|preface|front ?matter|message from|author index|subject index)\b", re.I)
SRC = DATA / "sources"
READ = "2026-12-23"
# the parts of a conference: id, kind (see CONFERENCE-ATLAS.md), name shown with every work
# the proceedings of 2009 print summaries of talks and workshops: they are shown as talks, not as papers
SUMMARY = {"Invited talk: ": "@invited ", "Tutorial summary: ": "@talk Tutorial: ", "Workshop summary: ": "@talk Workshop summary: "}
TRACKS = [("position", "paper", "Position Paper Track")]


def code(pid):
    """a dblp person id in letters: "67/2499-3" -> "Dblpghxcejjyd" """
    table = {"/": "x", "-": "y", **{str(i): "abcdefghij"[i] for i in range(10)}}
    return "Dblp" + "".join(c if c.isalpha() else table.get(c, "y") for c in pid.lower())


def clean_title(t):
    t = re.sub(r"<[^>]+>", "", html.unescape(t)).strip().replace("|", "/")
    t = re.sub(r"\s+", " ", t)
    if t.endswith(".") and not t.endswith(".."):
        t = t[:-1]
    if t[:1] in ("@", "#"):
        t = "\u200b" + t     # a title may not start like a command or a comment
    return t


def book(f):
    """(year of the conference, id of the track or "") of a record, None when it is not ICML itself"""
    m = BOOK.match(f[7])
    if not m or f[2] == "proceedings":
        return None
    year = int(m.group(1))
    return year, "position" if m.group(2) or year >= 2024 and f[3].startswith("Position:") else ""


def first_page(f):
    m = re.match(r"\d+", f[5])
    return int(m.group()) if m else 10 ** 6


def read_tsv(path):
    return [(ln.split("\t") + [""] * 8)[:8] for ln in pathlib.Path(path).read_text(encoding="utf-8").splitlines()
            if ln.strip() and not ln.startswith("# ")]


class People:
    """Writes the authors of a record as "Name {Main Name Dblp...}" and remembers their dblp ids."""

    def __init__(self, lines):
        spell = collections.defaultdict(collections.Counter)
        for f in lines:
            for a in html.unescape(f[4]).split(";"):
                name, _, pid = a.rpartition("#")
                if pid:
                    spell[pid][SUFFIX.sub("", name).strip()] += 1
        self.main = {pid: min(c, key=lambda n: (-c[n], n)) for pid, c in spell.items()}
        self.pid_of = {}

    def write(self, authors):
        out = []
        for a in html.unescape(authors).split(";"):
            name, _, pid = a.rpartition("#")
            shown = SUFFIX.sub("", name).strip()
            if pid:
                full = f"{self.main[pid]} {code(pid)}"
                self.pid_of[name_key(full)] = pid
                shown = f"{shown} {{{full}}}"
            if shown and shown not in out:
                out.append(shown)
        return out


def write_ids(path, pid_of, mark=MARK):
    """the dblp id of every person, after the decisions made by hand"""
    head = path.read_text(encoding="utf-8").split(mark)[0].rstrip() if path.exists() else ""
    if not re.search(r"(?m)^info:", head):
        head += "\n\ninfo:"
    body = [f'  - {{id: {k}, dblp: "{pid_of[k]}"}}' for k in sorted(pid_of)]
    path.write_text(head.lstrip() + "\n" + mark + "\n" + "\n".join(body) + "\n", encoding="utf-8")
    print(f"{path}: {len(body)} dblp ids")


def records(dblp):
    """all records of ICML itself; a record of the extra file replaces the one of dblp with the same key"""
    extra = read_tsv(SRC / "extra-icml.tsv")
    keys = {f[1] for f in extra}
    return [f for f in read_tsv(dblp) if f[1] not in keys and book(f)] + [f for f in extra if book(f)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dblp", required=True)
    args = ap.parse_args()
    lines = records(args.dblp)
    who = People(lines)
    by_year = collections.defaultdict(list)
    for f in lines:
        by_year[book(f)[0]].append(f)
    for year, recs in sorted(by_year.items()):
        extra = [f for f in recs if not f[1].startswith("conf/")]
        head = [f"# ICML {year}" if year >= 1993 else f"# Machine Learning Workshop {year} (the later ICML)"]
        if len(extra) < len(recs):
            head.append(f"# source: https://dblp.org/db/conf/icml/ (dblp XML dump https://dblp.org/xml/, read {READ})")
        if extra:
            src = {1985: "https://doi.org/10.1007/978-1-4613-2279-5", 2026: "https://proceedings.mlr.press/v306/"}
            head.append(f"# source: {src.get(year, 'https://www.crossref.org/')} (read {READ}):"
                        f" {len(extra)} works that dblp lacks (data/sources/extra-icml.tsv)")
        parts, left, seen = collections.defaultdict(list), [], set()
        for f in sorted(recs, key=lambda f: (bool(book(f)[1]), first_page(f), f[1])):
            title = clean_title(f[3])
            people = who.write(f[4])
            if FRONT.search(title) or not people:
                left.append(f"# {'front matter' if FRONT.search(title) else 'no authors in any source'}, left out: {title}")
                continue
            if title_key(title) in seen:
                left.append(f"# listed twice, kept once: {title}")
                continue
            seen.add(title_key(title))
            for start, mark in SUMMARY.items():
                if title.startswith(start):
                    title = mark + title[len(start):]
            parts[book(f)[1]].append(f"{title} | {'; '.join(people)}")
        body = list(parts.pop("", []))
        for tid, kind, name in TRACKS:
            if parts.get(tid):
                body += [f"@track {kind} {name}"] + parts.pop(tid) + ["@track"]
        if parts:
            raise SystemExit(f"{year}: unknown track {sorted(parts)}")
        head.append("# GAP: no sessions or session chairs (the proceedings list the papers only).")
        (PROGRAMS / f"{CONF}{year}.txt").write_text("\n".join(head + left + body) + "\n", encoding="utf-8")
        print(f"{CONF}{year}.txt: {len(seen)} works, {len(left)} left out")
    write_ids(DATA / "people.yaml", who.pid_of)


if __name__ == "__main__":
    main()
