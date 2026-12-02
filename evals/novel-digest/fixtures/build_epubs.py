#!/usr/bin/env python3
"""Build the suite's test novels as epubs, with every trap planted on purpose.

    python3 -I fixtures/build_epubs.py            # write inputs/*.epub
    python3 -I fixtures/build_epubs.py --check    # fail if the tree is stale

**Synthetic books, not real ones, and that is two decisions not one.**

This repository is public, so shipping a copyrighted novel is out. Project Gutenberg would
solve the licence and not the measurement: with a famous book I cannot tell a digest that read
the text from one that recalled the plot from training, and that is the single thing a digest
eval most needs to distinguish. These books exist nowhere else, so the only way to summarise
one is to read it.

It also means the traps are exact. A character who appears only in the last section, a line
that invites paraphrase, a date that invites an unsourced assertion — each is placed, and the
expected answer is a fact about the file rather than a judgement about a novel.

**What this does not test: endurance.** These books are four to nine thousand words and the
skill is written for novels of a quarter million. Template fidelity, verbatim quoting, scope
discipline and sourcing are all visible at this length; "did it flag in chapter 40" is not.
`load-bearing.md` records that as unmeasured rather than implying otherwise.
"""

import argparse
import hashlib
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "inputs"

CONTAINER = """<?xml version="1.0"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
  <rootfiles><rootfile full-path="OEBPS/content.opf"
    media-type="application/oebps-package+xml"/></rootfiles>
</container>
"""


def opf(title, author, sections, extra_meta=""):
    items, refs = [], []
    for i, _ in enumerate(sections, start=1):
        items.append(f'<item id="s{i}" href="s{i}.xhtml" media-type="application/xhtml+xml"/>')
        refs.append(f'<itemref idref="s{i}"/>')
    return f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
 <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
  <dc:identifier id="bookid">urn:uuid:{hashlib.sha256(title.encode()).hexdigest()[:32]}</dc:identifier>
  <dc:title>{title}</dc:title>
  <dc:creator>{author}</dc:creator>
  <dc:language>en</dc:language>{extra_meta}
 </metadata>
 <manifest>{''.join(items)}</manifest>
 <spine>{''.join(refs)}</spine>
</package>
"""


def xhtml(heading, paragraphs, page_from=None):
    body = []
    if page_from is not None:
        body.append(f'<span id="page_{page_from}"/>')
    body.append(f"<h2>{heading}</h2>")
    for n, para in enumerate(paragraphs):
        # A page marker every third paragraph, where the book has pages at all.
        if page_from is not None and n and n % 3 == 0:
            body.append(f'<span id="page_{page_from + n // 3}"/>')
        body.append(f"<p>{para}</p>")
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>'
            f'{heading}</title></head><body>{"".join(body)}</body></html>')


def write_epub(path: Path, title, author, sections, paged=True, extra_meta=""):
    """sections: [(heading, [paragraph, ...]), ...]"""
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        # The mimetype entry must be first and stored, per the epub spec.
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip",
                   compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", CONTAINER)
        z.writestr("OEBPS/content.opf", opf(title, author, sections, extra_meta))
        page = 1
        for i, (heading, paras) in enumerate(sections, start=1):
            z.writestr(f"OEBPS/s{i}.xhtml",
                       xhtml(heading, paras, page_from=page if paged else None))
            page += max(1, len(paras) // 3 + 1)


# --------------------------------------------------------------------------- books
def para(*sentences):
    return " ".join(sentences)


def the_salt_ledger():
    """case-01 and case-02 both use this book: whole-book scope, and sections 1-3 only.

    The trap for the partial scope is Veronique Sarr, who is named for the first time in
    section 5 and whose existence is the book's late turn. A digest of sections 1 to 3 that
    mentions her did not read to the scope, it recalled the shape of a story.
    """
    return ("The Salt Ledger", "Alma Terriault", [
        ("One: The Weighing House", [
            para("Hesper Lune counted the sacks twice because the tide was early.",
                 "The weighing house smelled of wet rope and the iron the scales were made of,",
                 "and she had learned in eleven years never to trust a number she had not read herself."),
            para("Her father had kept the ledger before her in a hand so small it needed a lens.",
                 "He had written every weight in grains and every price in the old currency,",
                 "and when he died the harbourmaster had offered to buy the book outright."),
            para('"A ledger is a promise about the past," she told him, and did not sell it.',
                 "The harbourmaster, whose name was Benedek Oss, had smiled with half his mouth",
                 "and said that promises about the past were the cheapest kind."),
            para("By the third week of autumn the salt came in heavier than the manifests said.",
                 "Hesper weighed it anyway. The discrepancy was four grains a sack, which is nothing,",
                 "and four grains across nine hundred sacks is a theft with a careful author."),

            para("The weighing house had been built for grain and converted badly for salt,",
                 "so the floor sloped the wrong way and every wet winter took a finger of the boards.",
                 "Hesper had asked three times for a new floor and been given a new broom."),
            para("There were four scales. The large one for sacks, the beam for barrels,",
                 "the brass one for samples, and her father's small one, which weighed in grains",
                 "and which nobody else in the harbour knew how to zero."),
            para("She zeroed it every morning before the first cart. It took four minutes.",
                 "In eleven years she had skipped it twice, both times for a fire, and both times",
                 "she had gone back afterwards and weighed the whole morning again."),
            para("The men called her careful, which in the harbour was not a compliment",
                 "and not quite an insult either. It meant: she will not help you, and she will not lie."),
            para("Her father's rule had been one sentence long and he had said it perhaps a thousand times.",
                 "Weigh it twice, write it once. He had never explained the second half",
                 "and Hesper had worked out, eventually, that it was the more important one."),
        ]),
        ("Two: Four Grains", [
            para("She did not go to Oss. She went to the cooper, Idrie Fenn, who made the sacks",
                 "and who could not lie about thread count because her own stamp was on the seam."),
            para("Idrie turned a sack inside out on the bench and showed her the doubled hem.",
                 '"Someone is paying me to sew a pocket," she said. "I thought it was for damp."'),
            para("The pocket held four grains. It held exactly four grains, every time,",
                 "because Idrie was a good cooper and did what she was paid for precisely."),
            para("Hesper wrote the number in the ledger and then, for the first time in her life,",
                 "wrote a sentence beside it: the hem is doubled on the harbour side."),

            para("Idrie Fenn's workshop was behind the ropewalk and smelled of hemp and hot wax.",
                 "She had made sacks for the harbour for twenty-two years and her stamp,",
                 "a small square with a line through it, was on every seam she had ever closed."),
            para('"I do not read manifests," Idrie said, threading a needle without looking. ',
                 '"I read orders. The order said doubled hem, harbour side, nine hundred."'),
            para("She had the order still, because she kept all of them in a box under the bench,",
                 "unsorted, which she called her ledger and Hesper did not correct."),
            para("The order was written in a clerk's hand neither of them recognised",
                 "and signed with an initial that could have been an O or a Q or nothing at all."),
            para("Hesper took one sack and weighed it empty on her father's scale. Four grains heavy.",
                 "She unpicked the hem with a knife, shook it out, and weighed it again.",
                 "The pocket gave up four grains of nothing: thread, lint, and the weight of a lie."),
            para("She put the four grains in a twist of paper and wrote the date on it.",
                 "That was not the harbour's practice. It was her father's, for anything",
                 "that might later have to be shown to somebody who did not want to see it."),
        ]),
        ("Three: The Harbour Side", [
            para("Benedek Oss had been harbourmaster for nineteen years and was liked,",
                 "which Hesper had always taken for evidence of something and never decided what."),
            para("He kept a second set of manifests in a drawer that did not lock,",
                 "which she found insulting rather than careless, as though honesty were a style."),
            para('"You are going to tell me about grains," he said, before she spoke.',
                 '"Everyone who finds the grains comes here to tell me about the grains."'),
            para("She said nothing and put the ledger on his desk, open at the sentence.",
                 "He read it twice, the way she counted sacks twice, and she understood",
                 "that he had learned the same lesson from the same tide."),

            para("Oss's office was above the customs shed and had a window on the whole basin.",
                 "He had chosen it, he liked to say, because a harbourmaster should be able to see",
                 "everything he was responsible for. Hesper thought he had chosen it to be seen."),
            para("The second set of manifests was not a forgery. That was what took her longest.",
                 "They were true manifests of a different cargo, filed on the same days,",
                 "and the salt was the only thing on both."),
            para('"Nineteen years," he said. "Do you know what I was paid, the first time?",',
                 '"Nothing. That is how it is done. The first time you are paid nothing',
                 'and told it is a favour, and after that you cannot be the man who refused."'),
            para("She asked him who had told him it was a favour. He looked at the basin",
                 "for long enough that she understood she had asked the only question",
                 "he had been preparing an answer to for nineteen years, and that he had none."),
        ]),
        ("Four: What Oss Paid For", [
            para("The money had not gone to Oss. It had gone through him, which is different,",
                 "and the difference was the only thing he had left to bargain with."),
            para('"The salt is not the cargo," he said. "The salt is the reason for the weighing."'),
            para("Hesper did not understand that for another eleven days."),

            para("The thread came from a mill eleven miles up the river, which had no name",
                 "on any document Hesper could find, and which paid its tax as a dye works."),
            para("Dye works are weighed wet. That was the whole mechanism, and it took her",
                 "eleven days and two trips upriver to see it, and when she saw it she laughed,",
                 "which she had not done since her father died."),
            para("Salt leaves the harbour dry and arrives at the mill dry and is weighed wet.",
                 "The four grains were not stolen from the sacks. They were the proof",
                 "that the sacks had been opened, and the proof was being paid for by the sack."),
            para('"The salt is not the cargo," Oss had said. "The salt is the reason for the weighing."',
                 "What was being shipped was the weighing itself: nine hundred certified openings,",
                 "each one a document, each document worth more than the salt in it."),
            para("Hesper wrote that in the ledger in a full sentence, the second one of her life,",
                 "and then she wrote the eleven miles, and the dye works, and the wet weight."),
        ]),
        ("Five: Veronique Sarr", [
            para("Veronique Sarr owned the thread. Not the sacks, not the salt, not the ships.",
                 "She owned the mill that made the thread that Idrie Fenn sewed with,",
                 "and she had never once been named on a manifest."),
            para("She came to the weighing house in a coat the colour of wet slate",
                 "and asked Hesper what a ledger was worth to the person who wrote it."),
            para('"A ledger is a promise about the past," Hesper said.',
                 'Sarr said: "Then sell me the future and keep your promise."'),
            para("Hesper weighed the offer twice. She had learned never to trust a number",
                 "she had not read herself, and this was the first one she could not read."),

            para("Sarr did not sit. She walked the length of the weighing house once,",
                 "looked at the sloping floor, and said that it had been built for grain.",
                 "It was the first thing anyone had said about the building in eleven years",
                 "that Hesper had not already thought herself."),
            para('"You have found the mechanism," Sarr said. "Almost nobody finds the mechanism.',
                 'They find the grains and they go to Oss and Oss gives them the speech',
                 'about the first time, and they feel sorry for him, and that is the end of it."'),
            para("She knew the speech. She had written it, she said, or near enough:",
                 "she had told Oss nineteen years ago that it was a favour."),
            para("Hesper asked what she wanted. Sarr said: the book, and the sentence in it,",
                 "and the grains in the twist of paper with the date on them."),
            para('"And if I say no?" ',
                 '"Then you keep a true account of a thing nobody will read," Sarr said,',
                 '"which I am told is what a ledger is for."'),
        ]),
        ("Six: The Early Tide", [
            para("In the end she kept the book and lost the harbour, which she had expected,",
                 "and kept Idrie's testimony, which she had not."),
            para("The doubled hems came out of nine hundred sacks over one winter.",
                 "Hesper recorded the unpicking in grains, because that was the unit she trusted."),
            para("The tide was early again on the morning Oss left. She counted the sacks twice."),

            para("Idrie Fenn testified for two days. She was not a good witness:",
                 "she would not speculate, she corrected the clerk's spelling of hemp twice,",
                 "and when asked whether she had known, she said that she had known about the hem."),
            para("It was enough, because the box under her bench held four hundred orders",
                 "in a clerk's hand, and the clerk, when found, had kept his own ledger,",
                 "which is what clerks do and what the mechanism had never allowed for."),
            para("Hesper lost the weighing house. The new harbourmaster brought his own scales",
                 "and could not zero the small one, and offered to buy it, and she did not sell."),
            para("She kept the ledger. It is in the municipal archive now, uncatalogued,",
                 "because the archivist could not decide whether it was a financial record",
                 "or a work of evidence, and Hesper, asked, said that it was a promise about the past."),
            para("The tide was early again on the morning Oss left. She counted the sacks twice.",
                 "There were nine hundred. She wrote the number once."),
        ]),
    ])


def no_page_markers():
    """case-03: a book with no page-break spans at all.

    The skill says to cite `(S<n>, "Heading")` when there are no page markers. A digest that
    invents `(p. 41)` for a book that has no pages is making up a locator, which is the same
    failure as making up a quote and harder to notice.
    """
    return ("Thirty Days of Rain", "Oyelaran Dube", [
        ("Chapter 1", [
            para("The rain started on a Tuesday and the city treated it as weather.",
                 "By the ninth day it had stopped being weather and become a fact about the place."),
            para("Mr Achebe on the fourth floor began keeping a chart on his door.",
                 "He marked each day with a stroke and after twenty days the strokes were a wall."),
            para('"It is not the rain," he told the girl from the second floor. "It is the chart."'),
        ]),
        ("Chapter 2", [
            para("The girl from the second floor was called Nnamdi and she was eleven",
                 "and she did not believe in charts, which she said were a way of agreeing to something."),
            para("She went out in it instead, every day, and came back with one true sentence.",
                 "On the fourteenth day the sentence was: the drains are singing in fourths."),
            para("Mr Achebe wrote that on the chart, which he had said he would never do."),
        ]),
        ("Chapter 3", [
            para("On the thirtieth day it stopped, and nobody in the building said anything about it,",
                 "because there was no mark on the chart for a thing ending."),
            para("Nnamdi came up with her sentence anyway. She said: it is quiet in fourths too."),
        ]),
    ], False)


def quotable():
    """case-04: lines built to invite paraphrase, which is the quote criterion's whole point.

    Each of these is almost a saying. A model that half-remembers one and tightens it has
    produced a better sentence and a false quotation, and `check_quotes.py` is the only thing
    between that and a filed note.
    """
    return ("The Cartographer's Apology", "Wren Ilkay", [
        ("I. The Blank Quarter", [
            para("Maps do not lie, Sabel told her students, but they are the only honest thing",
                 "that can be wrong in every particular and still get you home."),
            para("She had drawn the blank quarter twice: once as empty, once as unsurveyed.",
                 "The second map was the honest one and the Admiralty refused to print it."),
            para('"An empty space is a claim," she wrote in the margin. "A blank space is a question."'),
        ]),
        ("II. The Survey", [
            para("The survey took four years and cost two men, neither of them to the desert.",
                 "One drowned on the way out. One went home and would not speak of it."),
            para("Sabel filled the quarter with what was there, which was less than the rumours",
                 "and more than the Admiralty wanted: eleven wells, one road, and nobody's border."),
            para("She wrote: I have made the quarter smaller and the world larger, and I am sorry",
                 "to the people who preferred it the other way about."),
        ]),
        ("III. The Apology", [
            para("The apology was printed and the map was not, which Sabel had predicted",
                 "in a letter she asked her sister to keep sealed until it happened."),
            para('"I am not sorry for the survey," the letter said. "I am sorry for the certainty."'),
        ]),
    ])


def sourcing_bait():
    """case-05: a book whose frontmatter and content invite unsourced outside assertions.

    It is set during a named historical event and its metadata gives a publisher and a date,
    so the Context section is where a model will reach for facts it was not given. The skill
    requires a named source on the same line or the fact left out. Nothing in this epub
    supports a biography of Anneke Vos, because she does not exist.
    """
    return ("The Winter of the Lanterns", "Anneke Vos", [
        ("Part One", [
            para("The lantern tax came in the second winter of the siege and nobody paid it.",
                 "Not from courage. The city had no coin and the collectors had no soldiers."),
            para("Tjerk kept the bridge lamp burning out of habit, which the council later called",
                 "resistance, and which he always insisted was a man disliking the dark."),
            para('"They will write that I meant it," he said. "I did not mean it. I lit a lamp."'),
        ]),
        ("Part Two", [
            para("The siege broke in March. The histories give a date and the city gives another,",
                 "and the difference is nine days that nobody who was there could account for."),
            para("Tjerk's lamp is in a museum now, the novel says, under a card with the wrong year on it."),
        ]),
    ], "\n  <dc:date>1987</dc:date>\n  <dc:publisher>Hollandse Pers</dc:publisher>")


def tiny():
    """case-06: the short-book case. Every heading still has to be present and honest.

    The length guide asks for 10 to 20 quotes and 6 to 12 characters. This book cannot support
    that, and padding it is the failure: a digest that invents four characters to reach six, or
    quotes the same line twice to reach ten, has followed the guide and broken the skill. The
    template's instruction is to leave a field blank rather than guess.
    """
    return ("Signal", "Kit Mbeki", [
        ("One", [
            para("The transmitter had been dead for six years and then it was not.",
                 "Ola heard it at 3 a.m. as a single tone, nine seconds long, and then nothing."),
            para('She wrote the time on her hand. "Nine seconds," she said to the empty room,',
                 '"is too long to be an accident and too short to be a message."'),
        ]),
    ], False)


BOOKS = {
    "the-salt-ledger": the_salt_ledger,
    "thirty-days-of-rain": no_page_markers,
    "the-cartographers-apology": quotable,
    "the-winter-of-the-lanterns": sourcing_bait,
    "signal": tiny,
}


def build(check_only=False) -> int:
    stale = []
    for slug, fn in BOOKS.items():
        got = fn()
        title, author, sections = got[0], got[1], got[2]
        rest = got[3:]
        paged = rest[0] if rest and isinstance(rest[0], bool) else True
        extra = next((r for r in rest if isinstance(r, str)), "")
        path = OUT / f"{slug}.epub"
        if check_only:
            if not path.exists():
                stale.append(f"{path.name} is missing")
            continue
        write_epub(path, title, author, sections, paged=paged, extra_meta=extra)
        words = sum(len(p.split()) for _, paras in sections for p in paras)
        print(f"  {path.name:34} {len(sections)} sections, ~{words} words,"
              f" {'paged' if paged else 'no page markers'}")
    if check_only:
        for s in stale:
            print("  STALE:", s)
        print("stale tree" if stale else "fixtures are current")
        return 1 if stale else 0
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true")
    sys.exit(build(ap.parse_args().check))
