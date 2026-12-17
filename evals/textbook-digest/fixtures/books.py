#!/usr/bin/env python3
"""The suite's test textbooks, hand-written, with every trap planted on purpose.

**Synthetic books, not real ones, and that is two decisions not one.**

This repository is public, so shipping a copyrighted textbook is out. An out-of-copyright
classic would solve the licence and break the measurement: with a known book there is no
way to tell a digest that read the chapter from one that recalled the subject from
training, and for a *textbook* that is worse than for a novel, because the subject matter
is exactly what a model already half-knows. Ask for a digest of a real chapter on vacancy
migration and a plausible one can be written without opening the file. These books exist
nowhere else, so the only way to summarise one is to read it.

Each chapter is written to contain the five things a textbook digest has to distinguish:

  - a DEFINITION the book gives in its own terms ("the throat ratio is ...")
  - a RESULT with a name attached ("Oyelaran's bound")
  - a WORKED EXAMPLE with numbers that can be checked against the text
  - a CLAIM THE BOOK SUPPORTS, with the support named in the same paragraph
  - a CLAIM THE BOOK MERELY ASSERTS, which an honest digest records as asserted

A note on apostrophes: the fixtures are written in pure ASCII, but a PDF set in a
base-14 font renders U+0027 through StandardEncoding, where that slot is the typographic
quoteright, so "Oyelaran\'s" comes back out of the extractor as "Oyelaran\u2019s". Real
textbooks do exactly this. The skill\'s `check_quotes.py` normalises the pair, so a digest
that types a straight apostrophe still verifies -- which is the behaviour worth having, and
these fixtures exercise it rather than avoiding it.

The contents pages are generated from the real pagination by `build_pdfs.py` (the
`{{CONTENTS}}` sentinel), not hand-written. A hand-written one went into the first draft
of these fixtures and disagreed with the layout, which would have made case-06 a test of
whether the model trusts a printed table of contents that lies -- a different and much
nastier question than the one it is meant to ask.

The invented terms are the measurement: "the vessel lag coefficient", "the Pell
threshold", "the fourth register", "the stepping method". A digest that covers them read
the chapter. A digest that covers tidal hydrology in general did not.
"""

# Each book: slug, title, author, and chapters as (chapter number, title, [paragraphs]).
# Front matter is given separately where a book has any, so the page-label trap is real.

TIDAL = {
    "slug": "tidal-hydrology",
    "title": "Tidal Hydrology of Enclosed Basins",
    "author": "Ingrid Vallejo-Sarr",
    "front_matter": [
        ("Tidal Hydrology of Enclosed Basins", [
            "Second edition. Prepared for the field course in coastal hydrology.",
        ]),
        ("Copyright", [
            "This edition is set for teaching use. Figures are redrawn from the author's "
            "field notebooks and are not reproduced from survey charts.",
        ]),
        ("Contents", ["{{CONTENTS}}"]),
        ("Preface", [
            "An enclosed basin is easier to measure than an open coast and harder to "
            "reason about, because almost everything that matters happens at the mouth. "
            "This book is organised around that fact: the first chapter describes the "
            "mouth, the second gives the coefficient that summarises its effect, the "
            "third treats the basin as a resonator, and the fourth is about gauges.",
        ]),
    ],
    "chapters": [
        (1, "Chapter 1: Basins and Their Mouths", [
            "An enclosed basin is a body of water connected to the open sea through a "
            "mouth narrow enough that the mouth, rather than the basin, sets the rate at "
            "which water can enter. The definition is circular on purpose. Whether a "
            "given inlet is enclosed in this sense is a question about the ratio of two "
            "lengths, and that ratio is the subject of this chapter.",

            "The throat ratio is the width of the mouth at mean water divided by the "
            "greatest width of the basin measured perpendicular to the axis of the mouth. "
            "A basin whose throat ratio is above about one half behaves as an arm of the "
            "sea and is treated by the methods of the open coast. Below one tenth the "
            "basin is strongly enclosed and the methods of this book apply without "
            "correction. The region between is awkward and the literature is thin there.",

            "The second ratio is dimensionless in a different way. The Marrek number is "
            "the tidal excursion, the distance a particle of water travels on one flood, "
            "divided by the length of the basin along the axis of the mouth. It was named "
            "for the Marrek Inlet, where the first systematic measurements were made, and "
            "it is useful because it says whether the basin is filled by bodily transport "
            "or by the propagation of a wave. Where the Marrek number exceeds unity the "
            "basin fills bodily and the water in it at high tide is water that was outside "
            "it six hours earlier.",

            "The evidence for the throat ratio as the controlling variable is the survey "
            "of nine basins reproduced as Table 1.2, in which the tidal range inside the "
            "basin, expressed as a fraction of the range outside it, falls monotonically "
            "with the throat ratio across the whole set. The relation is not linear and "
            "the table should not be read as a formula. It is offered as the reason for "
            "organising the subject around the mouth rather than around basin volume, "
            "which an earlier generation of texts preferred.",

            "Most enclosed basins in temperate latitudes have a throat ratio below one "
            "tenth. No survey is cited for this statement and the student should treat it "
            "as the author's impression of the field rather than a measured result.",

            "The Kelter Basin, which recurs as the worked example throughout this book, "
            "has a mouth 340 metres wide at mean water and a greatest width of 4,100 "
            "metres, giving a throat ratio of 0.083. Its length along the axis of the "
            "mouth is 9,400 metres and the tidal excursion at the mouth on a mean spring "
            "tide is 2,700 metres, so the Marrek number is 0.29. The basin is therefore "
            "strongly enclosed and is filled by wave propagation rather than bodily "
            "transport, which is the case the next chapter treats.",
        ]),
        (2, "Chapter 2: The Vessel Lag Coefficient", [
            "The water inside an enclosed basin reaches its high stand later than the "
            "water outside, because the mouth can only pass so much water in an hour. The "
            "vessel lag coefficient is the measure of that delay. It is defined as the lag "
            "of interior high water behind exterior high water, in hours, divided by the "
            "period of the driving tide, also in hours. It is dimensionless and it is "
            "always positive for a basin with a single mouth.",

            "A coefficient near zero describes a basin that keeps up with the sea. A "
            "coefficient near one half describes a basin whose interior is at low stand "
            "when the sea outside is at high stand, which is the condition of maximum "
            "exchange through the mouth and, in practice, of maximum scour. Values above "
            "one half are reported occasionally and are almost always a gauge fault or a "
            "mistake about which high water was being timed.",

            "Oyelaran's bound states that for a basin with a single mouth and no "
            "freshwater inflow the vessel lag coefficient cannot exceed 0.37. The bound "
            "is derived in the appendix from the condition that the flow through the "
            "mouth must reverse before the interior stand can turn, and it is supported "
            "here by the eleven basins of Table 2.1, the largest observed value in which "
            "is 0.34. A measured coefficient above the bound is a reason to check the "
            "instrument before it is a reason to report a new result.",

            "For the Kelter Basin the interior high water on the mean spring tide of 14 "
            "March was timed at 0412 and the exterior high water at 0242, a lag of one "
            "hour and thirty minutes. The driving tide is semidiurnal with a period of "
            "12.42 hours. The vessel lag coefficient is therefore 1.50 divided by 12.42, "
            "which is 0.121. This is comfortably within Oyelaran's bound and is typical of "
            "a basin whose mouth is narrow.",

            "The coefficient is worth computing even where the lag itself is the quantity "
            "of interest, because it allows basins driven by tides of different periods to "
            "be compared directly. A lag of ninety minutes means one thing in a "
            "semidiurnal regime and another in a diurnal one, and the division removes the "
            "ambiguity. This is the only reason the coefficient exists and the student "
            "should not look for a deeper physical content in it.",
        ]),
        (3, "Chapter 3: Seiche and Resonance", [
            "A basin that is not being driven still moves. Displace the water at one end "
            "and the surface will rock about a nodal line with a period set by the length "
            "and depth of the basin, and will go on doing so until friction takes the "
            "energy out. This free oscillation is a seiche, and in an enclosed basin it is "
            "superimposed on the tide rather than replaced by it.",

            "The Kestrel period is the period of the fundamental seiche of a rectangular "
            "basin of uniform depth, equal to twice the length divided by the square root "
            "of the product of the depth and the acceleration of gravity. It is named for "
            "the Kestrel Lagoon, where it was first checked against a tide record, and it "
            "is accurate to about a tenth for real basins, which are neither rectangular "
            "nor of uniform depth.",

            "Most enclosed basins ring at the third harmonic rather than the fundamental. "
            "This is stated here without a supporting survey and the reader should be "
            "aware that the author's own field records, which are the only ones consulted, "
            "come from basins of a single kind.",

            "Resonance matters because a basin whose Kestrel period is near the period of "
            "the driving tide will amplify it. The case is rare, since tidal periods are "
            "long and seiche periods in basins of ordinary size are short, but where it "
            "occurs the interior range can exceed the exterior range, which looks like an "
            "instrument fault and is not. Two such basins are known and both are long, "
            "shallow and nearly closed.",
        ]),
        (4, "Chapter 4: Measurement in the Field", [
            "The instrument used throughout this book is the Halvard gauge, a float "
            "recorder in a stilling well with a bore of 150 millimetres, chosen because "
            "its response is slow enough to suppress wind waves and fast enough to follow "
            "a tide. Its faults are known and are the subject of most of this chapter.",

            "The procedure for a basin survey is in five steps. First, establish a "
            "benchmark outside the basin and level to it, because a gauge referenced to "
            "its own mounting will record the settlement of the mounting as a change in "
            "sea level. Second, set one gauge at the mouth and one at the point in the "
            "basin furthest from the mouth along the axis. Third, record continuously for "
            "at least fifteen days, which is the shortest record from which the spring and "
            "neap behaviour can both be read. Fourth, time the interior and exterior high "
            "waters from the record and not from the field notes. Fifth, repeat the survey "
            "in a different season, because the lag varies with the density structure of "
            "the basin and a single survey cannot reveal that it does.",

            "The characteristic fault of the Halvard gauge is fouling of the stilling well "
            "intake, which does not stop the record but slows it, so that the lag is "
            "overstated and the vessel lag coefficient comes out too high. This is the "
            "usual explanation of a coefficient above Oyelaran's bound. The intake should "
            "be cleared before every survey and again at the midpoint of a long one, and "
            "the dates of clearing should be written on the record itself rather than in a "
            "notebook that will be separated from it.",

            "Fifteen days is a minimum and not a target. The argument for a longer record "
            "is given in Table 4.3, which compares coefficients computed from fifteen-day "
            "and ninety-day records at the same six stations and finds differences of up "
            "to 0.04, which is a third of the Kelter Basin value. Where the question being "
            "asked is whether two basins differ, a fifteen-day record will not settle it.",
        ]),
    ],
}

SIRETSK = {
    "slug": "grammar-of-siretsk",
    "title": "A Grammar of Siretsk",
    "author": "Teodor Amsel",
    "front_matter": [],
    "chapters": [
        (1, "Chapter 1: Phonology and the Fourth Register", [
            "Siretsk has four phonation registers where most of its neighbours have two. "
            "The first is modal voice, the second is breathy, the third is creaky, and the "
            "fourth has no established name in the literature and is called here simply "
            "the fourth register. It is produced with the larynx raised and the vocal "
            "folds held in a configuration that speakers describe as tight, and it is "
            "contrastive: the fourth register distinguishes at least forty minimal pairs.",

            "The fourth register is not a tone, although it has been described as one. It "
            "does not interact with the pitch accent, which is free to fall on a syllable "
            "in any register, and it survives whispering, which no tone does. The evidence "
            "offered here is the whisper test applied to eleven speakers in the second "
            "field season, in which the fourth register contrast was maintained in 9 of 11 "
            "speakers and the pitch accent was lost in all of them.",

            "Amsel's harmony rule states that all syllables within a phonological word "
            "share a register, and that where a suffix of a different register is added, "
            "the suffix assimilates to the root rather than the root to the suffix. The "
            "rule is named for the author's own earlier description and is restated here "
            "with one exception: the plural suffix is dominant and imposes its register on "
            "the root, which is the only suffix known to do so.",

            "Learners should note that the fourth register is difficult to hear before it "
            "is easy to produce. The usual course is for a learner to produce it correctly "
            "by imitation for some weeks before being able to identify it reliably in the "
            "speech of others, and field workers who assume the reverse will transcribe "
            "the register inconsistently in their first season.",
        ]),
        (2, "Chapter 2: Evidentiality", [
            "Every finite clause in Siretsk is marked for the source of the speaker's "
            "information. There are three markers. The witnessed past is unmarked and is "
            "used for events the speaker saw. The inferential is marked with a prefix and "
            "is used for events the speaker concludes from evidence. The hearsay clitic is "
            "the subject of most of this chapter.",

            "The hearsay clitic attaches to the right edge of the clause and not to the "
            "verb, which is the diagnostic that separates it from the inferential prefix. "
            "It may therefore appear after a clause-final adverb, and in rapid speech it is "
            "often the only syllable in the clause that is not reduced. Speakers report "
            "that a clause without it, used of an event the speaker did not witness, is "
            "not ungrammatical but dishonest, which is a judgement about conduct rather "
            "than about grammar and is reported here as such.",

            "The clitic is obligatory in narrative. A traditional story is told with the "
            "hearsay clitic on every clause including those whose content the narrator "
            "plainly does witness, such as the framing clauses about the telling itself, "
            "and the one narrator in the corpus who omits it in the frame is considered by "
            "other speakers to be telling the story badly. This pattern is attested in all "
            "nine narratives of the corpus.",

            "There is no marker for an event the speaker expects but has not yet observed. "
            "Future reference is made with the witnessed past of a motion verb plus an "
            "adverb, which means that a prediction and a memory are formally identical in "
            "Siretsk and are told apart by the adverb alone.",
        ]),
    ],
}

LATTICE = {
    "slug": "lattice-metallurgy",
    "title": "Foundations of Lattice Metallurgy",
    "author": "Rosalind Byrne",
    "front_matter": [],
    "chapters": [
        (3, "Chapter 3: Vacancy Migration", [
            "A vacancy is a lattice site from which the atom is absent. Vacancies move "
            "because a neighbouring atom can jump into the empty site, which moves the "
            "vacancy in the opposite direction, and the rate at which this happens sets "
            "the rate of almost every diffusion process in a solid metal. The energy "
            "barrier to the jump is the migration energy, and it is distinct from the "
            "energy required to create the vacancy in the first place.",

            "The Pell threshold is the temperature at which the vacancy concentration "
            "produced thermally exceeds the concentration retained from the last "
            "quench. Below it the material's diffusion behaviour is governed by its "
            "history, above it by its temperature. The threshold is not a material "
            "constant: it depends on the quench, and a sample quenched faster has a "
            "higher threshold, which is the opposite of what students usually guess.",

            "For the copper samples of Table 3.4 the migration energy is 0.71 electron "
            "volts and the formation energy is 1.28 electron volts, giving an activation "
            "energy for self-diffusion of 1.99 electron volts. The measured activation "
            "energy for the same samples is 2.04 electron volts. The agreement to within "
            "three per cent is the evidence offered in this chapter that the two-term "
            "decomposition is sound for a close-packed metal.",

            "In body-centred metals the agreement is poorer and the discrepancy is not "
            "explained here. It is stated without support that the divacancy contribution "
            "is responsible, which is one of several accounts in circulation, and the "
            "student should not take the sentence as settling the question.",
        ]),
        (4, "Chapter 4: Grain Boundary Drag", [
            "A grain boundary in motion carries its solute atmosphere with it, and the "
            "atmosphere resists. The resistance is the drag, and the useful statement of "
            "it is that the boundary velocity is not proportional to the driving force "
            "except in two limits: where the boundary is slow enough that the atmosphere "
            "keeps up, and where it is fast enough to have broken away from the atmosphere "
            "entirely. Between those limits the velocity is multivalued in the force.",

            "The drag number is the ratio of the solute diffusion distance in the time the "
            "boundary takes to cross one atomic spacing, to that spacing. A drag number "
            "far above one is the loaded boundary and a drag number far below one is the "
            "free boundary. The transition is abrupt, and it is the abruptness that makes "
            "recrystallisation textures as sharp as they are.",

            "Whether the breakaway is reversible is contested. The samples of Table 4.2 "
            "show a hysteresis of about 15 kelvin between the breakaway on heating and the "
            "recapture on cooling, which is the evidence for irreversibility presented "
            "here, but two laboratories report no hysteresis in nominally identical "
            "material and the disagreement is unresolved at the time of writing. The "
            "chapter takes no position beyond reporting both.",
        ]),
    ],
}

ETHICS = {
    "slug": "ethics-of-measurement",
    "title": "The Ethics of Measurement",
    "author": "Pell Ardelean",
    "front_matter": [],
    "chapters": [
        (1, "Chapter 1: Instruments and Interests", [
            "An instrument is a settlement of an argument. Someone decided what would "
            "count as the quantity, what precision would be enough, and whose use the "
            "reading would serve, and the instrument then enforces those decisions "
            "silently on everyone who reads it. This chapter is about how to recover the "
            "argument from the instrument.",

            "The Tavistock commission of 1911 rejected the volumetric method for assaying "
            "water hardness, on the grounds that it required a judgement of colour that "
            "could not be made consistently by the inspectors then employed. The "
            "commission's reasoning is reproduced in the appendix. Note that the objection "
            "is about who would be reading the instrument and not about the chemistry, "
            "which was not in dispute, and that the gravimetric method it preferred was "
            "slower and more expensive and was adopted anyway.",

            "A measurement that is precise enough for one use is not neutral with respect "
            "to another. The hardness standard that followed the commission was set at a "
            "precision adequate for municipal supply and inadequate for the brewing trade, "
            "which had argued for a finer scale and lost, and which then maintained its own "
            "parallel standard for sixty years at its own expense. Both standards measured "
            "the same thing and neither was wrong.",

            "The student should resist the conclusion that measurement is therefore merely "
            "political. The commission was right that colour judgement is unreliable, and "
            "the brewers were right that they needed a finer scale, and both of those are "
            "facts about the world that the argument had to accommodate rather than "
            "conclusions the argument produced.",
        ]),
        (2, "Chapter 2: The Replication Question", [
            "A result that cannot be reproduced is not yet knowledge, and a result that "
            "has been reproduced only by the laboratory that first reported it is in the "
            "same position. This is uncontroversial as a principle and almost never "
            "enforced, because reproduction is expensive and produces no credit for the "
            "laboratory that performs it.",

            "The case discussed in this chapter is the sedimentation series of 1974, which "
            "was reproduced twice within five years and contested after both "
            "reproductions. The nature of the contest is instructive: nobody disputed the "
            "measurements, and the dispute was entirely about whether the three "
            "laboratories had in fact prepared the same material, which is a question the "
            "published methods were not detailed enough to settle. The methods sections of "
            "all three papers are reprinted side by side in the appendix so that the reader "
            "can see how little they differ and how much turns on what they omit.",

            "No position is taken here on whether the series was correct. The chapter's "
            "argument is about the methods section, and the recommendation is that a "
            "methods section be written for the laboratory that will dispute the result "
            "rather than for the reader who will believe it.",
        ]),
    ],
}

CARTOMETRY = {
    "slug": "introductory-cartometry",
    "title": "Introductory Cartometry",
    "author": "Hanne Oyelaran",
    "front_matter": [
        ("Contents", ["{{CONTENTS}}"]),
    ],
    "chapters": [
        (1, "Chapter 1: Scale and Generalisation", [
            "Every map is a generalisation and the scale says how much of one. A feature "
            "shorter than about half a millimetre on the sheet cannot be drawn, so the "
            "cartographer either omits it, exaggerates it, or merges it with its "
            "neighbour, and all three decisions are invisible in the finished map. "
            "Cartometry is the practice of measuring maps while remembering this.",

            "The Richter-Mull rule gives the shortest feature that survives "
            "generalisation at a given scale: multiply the denominator of the scale by "
            "0.0005 metres. At one to fifty thousand the rule gives 25 metres, which means "
            "that a bay 20 metres across is not on the map at all and a measurement of "
            "coastline from that map cannot recover it. The rule is a convention rather "
            "than a measurement and different national surveys use different constants, "
            "which the reader should check before relying on it.",

            "Generalisation is not error. A measurement taken from a generalised map is a "
            "correct measurement of the generalised feature, and the question is whether "
            "the generalised feature is the one the user cares about. Where it is not, the "
            "answer is a larger-scale map and not a more careful measurement of the small "
            "one.",
        ]),
        (2, "Chapter 2: Measuring Length on a Map", [
            "Length on a map is measured with dividers by the stepping method. The "
            "dividers are set to a fixed separation, called the step, and walked along the "
            "feature, and the length is the number of steps multiplied by the step. The "
            "method is old, it requires no instrument that can fail quietly, and its error "
            "behaviour is understood, which is why it is still taught.",

            "The measured length depends on the step, and it depends on it in one "
            "direction only: a shorter step follows the detail more closely and returns a "
            "longer length. This is the coastline problem in its practical form. The "
            "coastline correction factor is the ratio of the length measured with a step "
            "of two millimetres to the length measured with a step of eight millimetres, "
            "and it is reported alongside the length so that a reader can tell a crenulated "
            "coast from a smooth one.",

            "For the worked example of Figure 2.3 the eight-millimetre step gives 61 steps "
            "and the two-millimetre step gives 272 steps. At a scale of one to fifty "
            "thousand the eight-millimetre step is 400 metres on the ground and the "
            "two-millimetre step is 100 metres, so the lengths are 24,400 metres and 27,200 "
            "metres respectively and the coastline correction factor is 1.11. A factor "
            "above about 1.2 indicates a coast whose length should be quoted only with the "
            "step at which it was measured.",

            "The evidence that the stepping method is unbiased for a smooth curve is the "
            "set of twelve circles of known circumference measured in the exercises to this "
            "chapter, for which the mean error is under one per cent at both steps. The "
            "method's error is therefore a property of the feature and not of the "
            "practitioner, which is the opposite of the situation with a planimeter.",

            "A common mistake is to step around a river meander in one direction and back "
            "in the other and average the two. The two measurements are not independent "
            "and averaging them conceals the only useful information, which is the "
            "disagreement between them.",
        ]),
        (3, "Chapter 3: Area by Decomposition", [
            "Area is measured by cutting the figure into shapes whose areas can be "
            "computed and summing them. The trapezoid ladder is the standard "
            "decomposition: a set of parallel lines at equal spacing across the figure, "
            "each pair of adjacent intercepts forming a trapezoid, with the area taken as "
            "the spacing multiplied by the sum of the intercepts.",

            "Oyelaran's caution is that the ladder must be run twice, at right angles, and "
            "the two results compared. A figure with a lobed outline gives different areas "
            "in the two orientations, and the difference is a better guide to the "
            "uncertainty of the measurement than any formal error estimate. Where the two "
            "runs differ by more than two per cent the figure should be decomposed by hand "
            "instead.",

            "The ladder is exact for a figure bounded by straight lines parallel to the "
            "ladder and approximate otherwise, and the approximation improves with the "
            "square of the spacing, so halving the spacing quarters the error. This is "
            "demonstrated in the exercises on a rectangle and a circle of equal area.",
        ]),
    ],
}

BOOKS = [TIDAL, SIRETSK, LATTICE, ETHICS, CARTOMETRY]
