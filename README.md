# ICML (ML Workshop) Authors Atlas

**Open the atlas: https://atlas-science.github.io/ICML_atlas/**

A map of the people of **ICML, the International Conference on Machine Learning** (it began in 1980 as the Machine Learning
Workshop): one of the largest yearly meetings on how a computer can learn from examples (thousands of letters marked "spam"
or "not spam") instead of following rules written by hand.

- Every circle is a person who took part in ICML.
- A line joins two people who wrote a paper together. A thicker line means more joint papers.
- People linked by a chain of co-authors (a co-author of a co-author, and so on) form a *group*.
  The colours show the largest groups.

Click a circle to see the person's ICML papers and co-authors.
Type a name or a word of a title in the search box.

## What is inside

Every meeting with published proceedings, from the third one in 1985 to the 43rd in 2026. The exact numbers of the current
build are in [`data/stats.json`](data/stats.json).

- **Papers**: the papers of the proceedings, with the *Position Paper Track* since 2024 (the person card names the track).
- **Programmes**: sessions, session chairs, invited talks, tutorials and panels, where a programme was found (see below).
  They are shown with a label and counted apart from the papers.
- **Workshops**: 168 workshops that were held only together with ICML are atlases of their own, because they have
  their own organizers and programme committees: papers, talks, panels and organizers of 2002-2026. The list is in
  [WORKSHOPS.md](WORKSHOPS.md). Their papers are not counted as ICML papers. Workshops that were also held with other
  conferences are in [ML-Workshops_atlas](https://github.com/ATLAS-science/ML-Workshops_atlas).

## Where the data come from

- [dblp](https://dblp.org/db/conf/icml/), the computer science bibliography (dump of 2026-12-22, licence CC0).
  dblp gives every author an id of their own, so two people with the same name stay two circles.
- [Proceedings of Machine Learning Research](https://proceedings.mlr.press/) (PMLR): every volume of 2013-2025 was compared
  with dblp on 2026-12-23, and no paper is missing. The papers of 2026, which are not in dblp yet, come from
  [volume 306](https://proceedings.mlr.press/v306/).
- [Crossref](https://www.crossref.org/), the register of paper numbers (DOI): the years 1985-1995 and 2004-2009 were compared
  with it, and the papers dblp lacks were added (`data/sources/extra-icml.tsv`).
- [icml.cc](https://icml.cc/), the site of the conference: the programmes, the old ones too, and the pages of the
  workshops. Each programme file names its page. The paper lists of 1996, 1998, 2000, 2002, 2003, 2005 and 2007-2016 were compared with these programmes as well.

## What is missing

- The papers of the first two meetings (1980 and 1983): no open catalogue lists them one by one.
- The programmes (sessions, chairs, invited talks) of 1985-1995, 1997, 2001, 2004 and 2006; the sessions of 1999.
- The session chairs of 1996, 2000, 2005, 2007, 2010, 2017-2021, 2024 and 2026: the programmes do not name them.
- Some author names of the papers that dblp lacks fit no single person in dblp and are written as printed.
- Most workshops before 2020: their pages name only the titles and the organizers. A workshop has a map here when at
  least one of its meetings has five or more known papers and talks.

Do you know something that is missing or wrong? Press "Suggestions & corrections" on the page, or open an
[issue](https://github.com/ATLAS-science/ICML_atlas/issues).

## Files

| File | What it is |
|---|---|
| `docs/` | the web page; `docs/parts/`: its data in small parts, loaded when you come closer or choose a person (`tools/atlas_parts.py`) |
| `data/programs/icml<year>.txt` | the papers and the programme of one conference, one line each ([format](data/programs/README.md)) |
| `data/workshops.yaml` | the list of conferences: number, dates, place |
| `data/sources/extra-icml.tsv` | the works dblp lacks |
| `data/sources/workshop-*.tsv`, `hosts.tsv` | the workshops and what was given there |
| `<workshop>/data/`, `docs/<workshop>/` | the data and the page of one workshop |
| `tools/import_dblp.py` | writes the programme files |
| `data/programme/`, `tools/add_programme.py` | the programmes, and the tool that adds them to the programme files |
| `tools/build_atlas.py`, `tools/check_atlas.py` | build and check the atlas (the same in all [conference atlases](CONFERENCE-ATLAS.md)) |
| `tools/import_workshops.py`, `tools/build_workshops.sh` | write and build the workshops |

To rebuild: `pip install -r requirements.txt`, then `python3 tools/check_atlas.py && python3 tools/build_atlas.py`.
