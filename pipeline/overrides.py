"""Hand-checked requirement fixes, read straight from the 2026-27 catalog pages.

G(title, need, slots, ...) builds one group. Slots are space separated; "A|B" means either one.
A code without a campus gets the program's home campus. `p` is a regex over "CODE AFF" used to
count courses that a prose rule describes ("any GOVT course"), `r` is the rule in plain words.
"""


import re

CAMPS = r'(CM|PO|PZ|SC|HM|KS|CG|JT|AF|JP|JM|CH|AA|AS)'


def G(t, n, slots='', e=0, r=None, p=None, px=None):
    toks = re.sub(r'(\w) ' + CAMPS + r'\b', r'\1@\2', slots).split() if slots else []
    g = {'t': t, 'n': n, 'o': [x.replace('@', ' ') for x in toks], 'e': e}
    if r: g['r'] = r
    if p: g['p'] = p
    if px: g['px'] = px
    return g


PHIL_INTRO = '|'.join(f'PHIL0{n} CM' for n in range(30, 40))

OVR = {
    # ---------------- CMC ----------------
    ('CM', 'Economics Major'): {
        'g': [G('Core', 4, 'ECON050 ECON101 ECON102 ECON125'),
              G('Electives', 6, e=1, p=r'^ECON(086|1\d\d[A-Z]?) CM$', px=r'^ECON(180|19\d)',
                r='Six economics electives: at least 4 Level II (they need ECON101 or ECON102) and up to 2 Level I (they need only ECON050). ECON120 and the accounting courses ECON086 and ECON149 to ECON160 are Level I, except ECON151, which is Level II.')],
        'dual': {'w': {'1': 2}, 'note': 'The dual major in economics needs at least 8 courses: you can drop 1 Level II and 1 Level I elective.'}},
    ('CM', 'History Major'): {
        'dual': {'w': {'4': 2}, 'note': 'Dual majors can drop 2 electives (7 courses minimum) but still need the distribution and research seminar requirements. At least 4 of the 7 at CMC.'},
        'g': [G('The United States', 1, r='One course focusing on the United States.', p=r'^HIST.* CM$'),
              G('Europe', 1, r='One course focusing on Europe.', p=r'^HIST.* CM$'),
              G('Asia, Latin America, Africa, or the Middle East', 1, r='One course focusing on one of these regions.', p=r'^HIST.* CM$'),
              G('Research seminar', 1, r='One CMC history course numbered 170 or higher.', p=r'^HIST1[7-9]\d[A-Z]? CM$'),
              G('Electives', 5, e=1, r='Five more history courses. One of your 9 must cover pre-1800 material. This is the multi-regional track; the thematic track swaps the first three for a 5-course concentration.', p=r'^HIST')]},
    ('CM', 'Middle East Studies Major'): {
        'g': [G('Core', 6, 'ARBC044 ECON140 GOVT070 HIST055 HIST056 ARBT190'),
              G('Electives', 4, e=1, r='Four courses on the Middle East, approved by the program advisor.'),
              G('Language', None, r='Proficiency in a Middle Eastern language. Arabic students can count ARBC044 in the core.')],
        'dual': {'w': {'1': 2}, 'note': 'The dual major in Middle East Studies needs at least 8 courses: you can drop 2 electives.'}},
    ('CM', 'Psychology Major'): {
        'g': [G('Introduction to Psychology', 1, 'PSYC030'),
              G('Lower-division core', 3, 'PSYC037|PSYC092 PSYC051|PSYC065|PSYC070|PSYC081 PSYC040|PSYC096|PSYC097',
                r='One course from each of the three clusters.'),
              G('Statistics', 1, 'PSYC109'),
              G('Research methods', 2, 'PSYC110 PSYC111', r='Taken together, before senior year.'),
              G('Electives', 3, e=1, r='Three upper-division psychology courses (numbered above 100 at CMC, not PSYC198).',
                p=r'^PSYC1\d\d[A-Z]? CM$', px=r'^PSYC(109|110|111|198)')],
        'dual': {'w': {'1': 1, '4': 1}, 'note': 'The dual major in psychology needs at least 8 courses: you can drop 1 lower-division cluster course and 1 upper-division elective.'}},
    ('CM', 'Philosophy, Politics and Economics (PPE) Major'): {
        'g': [G('Prerequisites', 3, f'ECON050 GOVT020|GOVT060|GOVT070 {PHIL_INTRO}',
                r='ECON050, GOVT020 (the chair may accept GOVT060 or GOVT070), and a CMC intro philosophy course numbered 030 to 039.'),
              G('CMC seminars and tutorials', 6, 'PPE001A PPE001B PPE011A PPE011B PPE110A PPE110B', r='Only open to students accepted into PPE.'),
              G('Electives', 3, 'ECON101', e=1, r='Three electives in at least 2 of the 3 fields. One must be ECON101, taken before PPE110A/B.')],
        'dual': {'w': {'2': 2}, 'note': 'The dual major in PPE needs 7 courses: you can drop 2 electives but still need ECON101.'}},
    ('CM', 'Government Major'): {
        'patch': {3: G('Intermediate courses', 2, 'GOVT050|GOVT055 GOVT112A|GOVT112B',
                       r='Two intermediate courses from 2 more subfields: American government and policy (any), public policy and organization (GOVT050 or GOVT055), or public law (GOVT112A or GOVT112B). If you take both GOVT060 and GOVT070, you need only one.'),
                  4: G('Electives', 4, e=1, r='Four government electives. At least two numbered 100 or above.', p=r'^GOVT')}},
    ('CM', 'Data Science Major'): {
        'patch': {0: [G('Python', 1, 'CSCI004 PZ|CSCI005 HM|CSCI040 CM'), G('Calculus', 1, 'MATH031')],
                  1: G('Core', 2, 'CSCI055|MATH055 CSCI046|CSCI060 HM', r='Discrete math and data structures, plus one linear algebra course below.'),
                  2: G('Linear algebra', 1, 'MATH060|MATH060C|CSCI048'),
                  9: None},
        'append': {8: 'PSYC308B CG|PSYC308C CG|PSYC308D CG'},
        'dual': {'w': {'9': 2}, 'note': 'The dual major in data science needs 2 prerequisites and 10 courses: you can drop both electives.'}},
    ('CM', 'Literature Major'): {
        'patch': {5: G('Electives', 2, e=1, r='Two literature electives. One of your 9 courses must be a single-author course.', p=r'^LIT')},
        'dual': {'w': {'5': 1}, 'wc': ['LIT100 CM'], 'note': 'The dual major in literature needs at least 7 courses: you can drop LIT100 and 1 elective.'}},
    ('CM', 'Public Policy Major'): {
        'patch': {6: G('Internship or research assistantship', 1, 'GOVT030',
                       r='An approved policy internship (for credit or not), the Washington Program internship (GOVT030), or a semester of policy research, for example at the Rose or Lowe Institute.')},
        'dual': {'w': {'4': 2}, 'note': 'The dual major in public policy needs at least 7 courses: you can drop 2 electives, but keep at least one economics and one government elective.'}},
    ('CM', 'Financial Economics Sequence'): {
        'patch': {4: G('Research project', 1, 'ECON180', r='Present and defend a financial economics research project, often your senior thesis. Thesis writers take ECON180.')}},
    ('CM', 'Religious Studies Major'): {
        'g': [G('Concentration', 4, r='Four courses in one concentration: Asian traditions, Western traditions, philosophy of religion and ethics, contemporary and women\'s studies, or one you design.', p=r'^RLST'),
              G('Electives', 3, e=1, r='Three religious studies electives, 2 outside your concentration.', p=r'^RLST'),
              G('Integrative religious studies', 2, 'RLST180 RLST190 PO')],
        'dual': {'g': [G('Religious studies', 6, r='Six religious studies courses chosen with your advisor.', p=r'^RLST'),
                       G('Integrative religious studies', 1, 'RLST180|RLST190 PO')],
                 'note': 'The dual major in religious studies needs at least 7 courses.'}},
    ('CM', 'Classical Studies Major'): {
        'g': [G('Core', 3, r='One CMC course in at least 3 of: government, history, literature, philosophy, religious studies.'),
              G('Language', 2, r='Two courses in one classical language.'),
              G('Electives', 3, e=1, r='Classics-related courses anywhere in the 5Cs, approved by classical studies faculty.'),
              G('Senior seminar', 1, 'CLAS190')],
        'dual': {'g': [G('Core', 3, r='One CMC course in at least 3 of: government, history, literature, philosophy, religious studies.'),
                       G('Electives', 4, e=1, r='Classics-related courses, up to 2 in classical languages. CLAS190 counts here.')],
                 'note': 'The dual major in Classical Studies needs 7 courses.'}},
    ('CM', 'Asian Studies Major'): {
        'g': [G('Introductory history', 1, 'HIST052|HIST059|HIST061', r='HIST052 for South Asia, HIST059 or HIST061 for East and Southeast Asia.'),
              G('Electives', 7, e=1, r='Seven upper-division courses from the Asian Studies list.'),
              G('Language', None, r='Three years of one Asian language at the college level.')],
        'dual': {'g': [G('Introductory history', 1, 'HIST052|HIST059|HIST061'),
                       G('Electives', 5, e=1, r='Five upper-division courses from the Asian Studies list, at least 2 taken in Claremont.'),
                       G('Language', None, r='Two years of one Asian language.')],
                 'note': 'The dual major in Asian Studies needs at least 6 courses plus 2 years of language.'}},
    ('CM', 'Spanish Major'): {
        'patch': {0: G('Spanish literature', 2, 'SPAN120A SC|SPAN125A SPAN120B SC|SPAN125B', r='One pair: SPAN120A and B (Scripps) or SPAN125A and B (CMC).')},
        'dual': {'g': [G('Spanish literature', 2, 'SPAN120A SC|SPAN125A SPAN120B SC|SPAN125B', r='One pair: SPAN120A and B (Scripps) or SPAN125A and B (CMC).'),
                       G('Electives', 5, e=1, r='Five full-credit Spanish electives, chosen with the CMC Spanish advisor.', p=r'^SPAN')],
                 'note': 'The dual major in Spanish needs at least 7 courses above SPAN033.'}},
    ('CM', 'French and Francophone Studies Major'): {
        'dual': {'w': {'1': 2}, 'note': 'The dual major in French and Francophone Studies needs at least 7 courses above FREN033, so 2 fewer electives.'}},
    ('CM', 'Ancient and Medieval Studies Sequence'): {
        'g': [G('Courses', 5, r='Five courses on periods before 1500 from at least 3 of: art history, classics, history, government, literature, philosophy, religious studies.')]},
    ('CM', 'Legal Studies Sequence'): {
        'g': [G('Courses', 5, r='Five approved legal studies courses from at least 3 of: economics, government, history, philosophy, psychology.')]},

    # ---------------- Pitzer ----------------
    ('PZ', 'Economics Major'): {
        'g': [G('Required', 8, 'ECON051 ECON052 ECON091 MATH030 ECON104 ECON105 ECON125 ECON198',
                r='Senior Seminar (ECON198) must be taken at Pitzer, fall of senior year.'),
              G('Upper-level electives', 4, e=1, r='Four more ECON courses numbered 100+ that need ECON051 or ECON052. Accounting and business law do not count.',
                p=r'^ECON1\d\d', px=r'^ECON(104|105|125|198|199)')]},
    ('PZ', 'Economics Minor'): {
        'g': [G('Required', 5, 'ECON051 ECON052 ECON091 MATH030 ECON104|ECON105'),
              G('Upper-level electives', 2, e=1, r='Two more upper-level ECON courses, separate from your major courses.', p=r'^ECON1\d\d', px=r'^ECON(104|105|198|199)')]},
    ('PZ', 'Mathematics Major'): {
        'g': [G('Core', 6, 'MATH030 MATH031 MATH032 MATH060 MATH102 MATH055', r='Calculus with a C or better. Placement or AP can replace some calculus.'),
              G('Depth and breadth', 5, e=1, r='Five upper-division math courses (100+), chosen with your advisor.', p=r'^MATH1\d\d', px=r'^MATH(102|198|199)'),
              G('Applications and connections', 2, e=1, r='Two courses outside math that use it, like computer science, science or engineering.'),
              G('Communication', 1, 'MATH198', r='Math Forum, a 0-credit course.')]},
    ('PZ', 'Mathematics Minor'): {
        'g': [G('Required', 5, 'MATH031 MATH032 MATH055 MATH060 MATH198'),
              G('Electives', 2, e=1, r='Two more math courses (not precalculus or Calculus I), at least one numbered 100+.', p=r'^MATH', px=r'^MATH0(2\d|30)')]},
    ('PZ', 'Political Studies Major'): {
        'g': [G('Introductory', 2, 'POST020|POST020A POST030 POST040 POST050 POST060', r='Two intro courses, ideally at Pitzer in your first year.'),
              G('Research methods', 1, 'POST070'),
              G('Sub-field courses', 4, r='At least one in each: US politics, comparative politics, political philosophy, global politics.', p=r'^POST'),
              G('Upper-level sub-field', 3, e=1, r='Three upper-level courses in one sub-field.', p=r'^POST1'),
              G('Senior seminar', 1, 'POST195')]},
    ('PZ', 'Psychology Major'): {
        'g': [G('Foundations', 4, 'PSYC010 PSYC091 PSYC092 PSYC092P', r='Intro, stats, and research methods with practicum, by the end of sophomore year.'),
              G('Diversity (DIV)', 1, 'PSYC117 PSYC124 PSYC130 PSYC193', r='One course on diversity in psychology, or another your adviser approves.'),
              G('Research practicum (PRA)', 2, 'PSYC111P PSYC130P PSYC151P PSYC180P PSYC186', r='One specialized research practicum, plus a second practicum or an internship.'),
              G('Seminar (SEM)', 1, 'PSYC117 PSYC124 PSYC128 PSYC130 PSYC138 PSYC152 PSYC155 PSYC180 PSYC182 PSYC184 PSYC187 PSYC193 PSYC195 PSYC197'),
              G('Capstone', 1, 'PSYC189', r='An advanced seminar or PSYC189, senior year.'),
              G('Content areas', 5, e=1, r='Five courses covering at least 4 of: biological, cognitive, clinical or community, developmental, social or personality.', p=r'^(PSYC|COGS|NEUR)')]},
    ('PZ', 'Data Science Minor'): {
        'g': [G('Intro to computer science (Python)', 1, 'CSCI005L HM|CSCI004|CSCI006|CSCI051P PO|CSCI040 CM|DS001 SC'),
              G('Intro to statistics', 1, 'MATH052|ECON091|PSYC091|SOC101'),
              G('Intro to data science', 1, 'CSCI036 CM|CSCI036|CSCI035 HM|DS002 SC'),
              G('Data science ethics', 1, 'PSYC183 SC|DS108'),
              G('Electives', 2, e=1, r='Two electives chosen with your data science advisor: upper-level stats, GIS, bioinformatics, machine learning, computing.')]},
    ('PZ', 'Media Studies Major'): {
        'g': [G('Introductory', 3, 'MS049 PO|MS049|MS049 SC MS050 PO|MS050|LIT130 CM', r='Intro to media studies, intro to film, and one intro production course.'),
              G('Intermediate theory and practice', 6, e=1, r='Six intermediate courses; at least 3 from the media studies list, with at least one theory course.', p=r'^MS'),
              G('Advanced theory and practice', 2, e=1, r='Two courses from the advanced list.', p=r'^MS1'),
              G('Senior seminar', 1, r='The media studies senior seminar.')]},

    # ---------------- Scripps ----------------
    ('SC', 'Economics Major'): {
        'g': [G('Prerequisite', 1, 'MATH030', r='Calculus I, before ECON101.'),
              G('Core', 5, 'ECON050 ECON101 ECON102 ECON120 ECON125', r='Take the core at Scripps.'),
              G('Electives', 5, e=1, r='Five economics electives. At least 3 need ECON101 or ECON102, and at least 2 taken at Scripps.', p=r'^ECON1\d\d', px=r'^ECON(101|102|120|125|191)'),
              G('Senior thesis', 1, 'ECON191')],
        'dual': {'w': {'2': 1}, 'note': 'Dual majors take 4 electives instead of 5, with at least 2 that need intermediate theory.'}},
    ('SC', 'Economics Minor'): {
        'g': [G('Required', 3, 'ECON050 ECON101 ECON102'),
              G('Electives', 4, e=1, r='Four economics electives.', p=r'^ECON', px=r'^ECON(050|101|102)')]},
    ('SC', 'Psychology Major'): {
        'g': [G('Introduction', 1, 'PSYC052', r='Prerequisite for upper-division psychology. AP 4 or 5 may count.'),
              G('Methods and statistics', 3, 'PSYC103 PSYC104 PSYC104L', r='Must be taken at Scripps.'),
              G('Upper-division psychology', 6, e=1, r='Six upper-division courses: at least one in human function in a social context, one in basic processes, and two at Scripps.', p=r'^PSYC1\d\d', px=r'^PSYC(103|104|104L|19\d)'),
              G('Senior thesis', 1, r='A senior thesis in psychology.')]},
    ('SC', 'Politics Major'): {
        'g': [G('Breadth', 3, 'POLI100 POLI110 POLI120 POLI130 POLI140 POLI150', r='Three of the six survey courses, as early as you can.'),
              G('Subfield concentrations', 4, e=1, r='Two courses in each of two subfields that match your survey courses.', p=r'^(POLI|GOVT|POST|POLI)'),
              G('Focus', 4, e=1, r='Four courses on one topic, chosen with your advisor. Up to 2 subfield courses can double count.'),
              G('Research skills', 1, 'POLI180|POLI184', r='A research methods class by fall of senior year. Similar classes on other campuses can count.'),
              G('Senior thesis', 1, 'POLI191')]},
    ('SC', 'Mathematics Major'): {
        'g': [G('Prerequisites', 3, 'MATH030 MATH031 MATH032', r='Calculus I to III. These do not count toward the 8 major courses.'),
              G('Core', 3, 'MATH060 MATH102|MATH111 MATH131|MATH171'),
              G('Electives', 5, e=1, r='Five upper-division math courses numbered above 100.', p=r'^MATH1\d\d', px=r'^MATH(102|111|131|171|191)'),
              G('Senior thesis', 1, 'MATH191')]},
    ('SC', 'Computer Science Minor'): {
        'g': [G('Intro programming', 1, 'MS059|BIOL099 KS|PHYS108 KS|CSCI040 CM|CSCI005 HM|CSCI004 PZ'),
              G('Data structures', 1, 'CSCI022 CM|CSCI046 CM|CSCI035 HM|CSCI060 HM'),
              G('Discrete math', 1, 'MATH055|CSCI070 HM'),
              G('Linear algebra', 1, 'MATH060'),
              G('Electives', 2, e=1, r='Two electives chosen with a CS minor advisor, ideally tied to your major.')]},
    ('SC', 'Data Science Minor'): {
        'g': [G('Programming (DS1)', 1, 'DS001|CSCI005 HM|CSCI051 PO|CSCI040 CM'),
              G('Foundations of data science (DS2)', 1, 'DS002|DS002R PO|CSCI036 CM|CSCI036 PZ|CSCI035 HM'),
              G('Probability and statistics (DS3)', 1, 'BIOL174L KS|BIOL175 KS|ECON120|PSYC103|MATH052 CM'),
              G('Ethics and justice (DS4)', 1, 'PSYC183|DS183'),
              G('Linear algebra', 1, 'MATH060'),
              G('Upper-division electives', 2, e=1, r='Two upper-division courses (100+) approved by a data science minor advisor.')]},
    ('SC', 'Media Studies Major'): {
        'g': [G('Introductory', 3, 'MS049 PO|MS049 PZ|MS049 MS050 PO|MS050 PZ|LIT130 CM', r='Intro to media studies, intro to film, and one intro production course.'),
              G('Intermediate theory and practice', 6, e=1, r='Six intermediate courses; at least 3 from the media studies list, with at least one theory course.', p=r'^MS'),
              G('Advanced theory and practice', 2, e=1, r='Two courses from the advanced list.', p=r'^MS1'),
              G('Senior seminar', 1, r='The media studies senior seminar.')]},

    # ---------------- Harvey Mudd ----------------
    ('HM', 'Computer Science'): {
        'g': [G('Foundation', 4, 'CSCI060|CSCI042 MATH055 CSCI070 CSCI081'),
              G('Kernel', 3, 'CSCI105 CSCI123 CSCI140'),
              G('Clinic', 2, 'CSCI183 CSCI184', r='Two semesters in a row, in order.'),
              G('Colloquium', 4, 'CSCI195', r='Four semesters of CSCI195 in junior and senior years.'),
              G('Electives', 9, e=1, r='Nine credits of upper-division CS electives (CSCI above 100 not used elsewhere, plus some approved math and engineering courses).', p=r'^CSCI1\d\d', px=r'^CSCI(105|123|140|183|184|195)')]},
    ('HM', 'Computer Science Minor'): {
        'g': [G('Required', 3, 'MATH055 CSCI060|CSCI042 CSCI070'),
              G('One of', 1, 'CSCI105 CSCI123 CSCI131 CSCI140'),
              G('Electives', 3, e=1, r='Three credits of upper-division CS electives, approved by your minor advisor.', p=r'^CSCI1\d\d')]},
    ('HM', 'Mathematics'): {
        'g': [G('Major core', 6, 'MATH055 MATH062|MATH151 MATH082 MATH131 MATH171 MATH180', r='Finish before senior year.'),
              G('Computational mathematics', 1, 'CSCI081 CSCI142 MATH164 MATH165 MATH168'),
              G('Clinic or thesis', 2, 'MATH193|MATH197', r='Two semesters of Math Clinic or Senior Thesis, senior year.'),
              G('Mathematics forum', 1, 'MATH198'),
              G('Electives', 3, e=1, r='Three math electives numbered over 100, totaling at least 7 credits.', p=r'^MATH1\d\d', px=r'^MATH(131|151|171|180|193|197|198)')]},
    ('HM', 'Mathematics Minor'): {
        'g': [G('Required', 2, 'MATH055 MATH082'),
              G('Electives', 4, e=1, r='Four more math courses totaling 12 credits at Mudd, approved by the math department.', p=r'^MATH1\d\d')]},
    ('HM', 'Joint Major in Computer Science and Mathematics'): {
        'g': [G('Kernel', 4, 'MATH055 CSCI060|CSCI042 CSCI081 MATH168|CSCI140'),
              G('Computer science', 1, 'CSCI070'),
              G('Mathematics', 4, 'MATH062|MATH151 MATH082 MATH131 MATH171'),
              G('Electives', 12, e=1, r='12 credits of upper-division technical electives, at least 6 in math and 6 in CS.', p=r'^(MATH|CSCI)1\d\d')]},

    # ---------------- Pomona ----------------
    ('PO', 'Economics Major'): {
        'g': [G('Core', 6, 'ECON051 ECON052 ECON057 ECON101 ECON102 ECON107|ECON167', r='Take the core at Pomona, C- or better.'),
              G('Calculus', 1, 'MATH030|MATH031|MATH032', r='One calculus course (MATH030 or higher) at Pomona.'),
              G('Upper-division electives', 5, e=1, r='Five economics courses numbered 115+. At least 2 numbered ECON150 or above. At least 3 at Pomona. One accounting course can count.', p=r'^ECON1(1[5-9]|[2-8]\d)', px=r'^ECON(167|190|195)'),
              G('Senior exercise', 2, 'ECON190 ECON195', r='ECON190 is spring only.')]},
    ('PO', 'Economics Minor'): {
        'g': [G('Required', 5, 'ECON051 ECON052 ECON057 ECON101 ECON102'),
              G('Electives', 3, e=1, r='Three economics courses numbered 115+, at least one ECON150 or above.', p=r'^ECON1(1[5-9]|[2-8]\d)')]},
    ('PO', 'Computer Science Major'): {
        'g': [G('Introductory', 3, 'CSCI051 CSCI054 CSCI062', r='CSCI050 or prior programming experience first.'),
              G('Mathematics', 1, 'MATH058|MATH060', r='By the end of junior year.'),
              G('Core', 3, 'CSCI101 CSCI105 CSCI140', r='At least two by the end of junior year.'),
              G('Electives', 3, e=1, r='Three more upper-division CS courses. Independent study and senior exercise do not count.', p=r'^CSCI1\d\d PO$', px=r'^CSCI(101|105|140|188|190|191)'),
              G('Senior seminar', 1, 'CSCI190', r='Both semesters of senior year, plus 24 colloquium talks.')]},
    ('PO', 'Computer Science Minor'): {
        'g': [G('Introductory', 3, 'CSCI051 CSCI054 CSCI062', r='CSCI050 or prior programming experience first.'),
              G('Upper-division', 3, e=1, r='Three upper-division CS courses (core or elective).', p=r'^CSCI1\d\d PO$')]},
    ('PO', 'Mathematics Major'): {
        'g': [G('Calculus and linear algebra', 4, 'MATH030 MATH031 MATH032|MATH067 MATH060', r='You can place out of some of these.'),
              G('Statistics', 1, 'MATH058|MATH058B|ECON057'),
              G('Track courses', 8, e=1, r='Eight upper-division courses within one track, chosen with a math advisor.', p=r'^MATH1\d\d', px=r'^MATH(190|191)'),
              G('Senior exercise', 2, 'MATH190 MATH191')]},
    ('PO', 'Politics Major'): {
        'g': [G('General courses', 8, e=1, r='Eight graded politics courses (POLI001A to POLI189), with at least one in each of the four subfields.', p=r'^POLI(0\d\d|1[0-8]\d)'),
              G('Senior seminar', 1, 'POLI190B|POLI190C|POLI190D'),
              G('Senior examination', 1, 'POLI193')]},
    ('PO', 'Psychological Science Major'): {
        'g': [G('Introduction', 1, 'PSYC051'),
              G('Research design and statistics', 2, 'PSYC157 PSYC158'),
              G('Lab courses', 2, 'PSYC131A PSYC143 PSYC154 PSYC160 PSYC162 PSYC163'),
              G('Culture, ethnicity and psychology', 1, 'PSYC084 CH|PSYC125 AF|PSYC150 AF|PSYC153 AA|PSYC180N CH'),
              G('Electives', 3, e=1, slots='PSYC106 PSYC108 PSYC123 PSYC131 PSYC133 PSYC135 PSYC137 PSYC140 PSYC141 PSYC147 CH PSYC154A PSYC156 PSYC170 PSYC176 ECON130',
                r='Three electives for breadth. Similar courses at other 5C psychology departments can count.'),
              G('Advanced seminar and senior exercise', None, r='One advanced seminar and the senior exercise. See the catalog page.')]},
    ('PO', 'Data Science Minor'): {
        'g': [G('Programming', 1, 'CSCI050|CSCI051|CSCI005 HM|CSCI040 CM|CSCI004 PZ|MS059 SC|BIOL099 KS|DS001 SC'),
              G('Intro to statistics', 1, 'MATH058|MATH058B|ECON057|LGCS123|PSYC158'),
              G('Foundations of data science', 1, 'DS002R|DS002 SC|CSCI036 CM|CSCI036 PZ'),
              G('Ethics and justice', 1, 'ANTH015|DS107 PZ|DS108 PZ|PHIL035 CM|PHIL036|PHIL058 PZ|PHIL125 HM|PHIL198 SC|PPE100|PSYC183 SC'),
              G('Linear algebra', 1, 'MATH060'),
              G('Upper-division course', 1, e=1, r='One upper-division course involving data, chosen with a data science minor advisor.'),
              G('Capstone', 1, 'DS190', r='Half-credit project, fall of senior year.')]},
    ('PO', 'Neuroscience Major'): {
        'g': [G('Basic science', 6, 'BIOL040 BIOL041C CHEM010A|CHEM020A|CHEM050 CHEM010B|CHEM020B MATH030|CSCI051 PSYC051',
                r='Calculus can be covered by AP or IB scores.'),
              G('Statistics', 1, 'NEUR157|MATH058|MATH058B|MATH150'),
              G('Introductory neuroscience', 2, 'NEUR101A NEUR101B', r='Usually sophomore year.'),
              G('Core lab courses', 2, 'NEUR105 NEUR118 NEUR122 NEUR130 NEUR168 NEUR178'),
              G('Elective', 1, e=1, slots='NEUR103 NEUR123 NEUR151 BIOL161 KS PSYC180W NEUR189E'),
              G('Senior exercise', 2, 'NEUR190 NEUR191|NEUR192|NEUR194A')]},
    ('PO', 'Cognitive Science Major'): {
        'g': [G('Introductory', 3, 'LGCS010 LGCS011 CSCI051|CSCI005 HM|CSCI006 PZ', r='Pomona students take CSCI050 plus CSCI051.'),
              G('Statistics', 1, r='Any intro statistics course.'),
              G('Distribution', 3, r='Three courses, each from a different category: linguistics, cognitive science methods, philosophy of mind, cognition and the arts, the brain and cognition.'),
              G('Concentration', 3, e=1, r='Three courses around one cognitive science theme, approved by the coordinator.'),
              G('Seminar', 1, 'LGCS183|LGCS184|LGCS185|PHIL185C PZ|PSYC180H'),
              G('Senior thesis', 1, 'LGCS191', r='Both semesters of senior year.')]},
    ('PO', 'Philosophy, Politics and Economics Major'): {
        'g': [G('Philosophy', 4, 'PHIL031|PHIL032|PHIL035|PHIL038 PHIL033|PHIL034 PHIL040|PHIL042|PHIL043', r='Plus one more philosophy course or PPE100.'),
              G('Politics', 4, 'POLI001A|POLI001B POLI003|POLI005|POLI008 POLI033A|POLI033B', r='Plus one more politics course (POLI010+) or PPE100.'),
              G('Economics', 4, 'ECON051 ECON052 ECON102', r='Plus one more economics course or PPE100.'),
              G('Depth of study', 2, e=1, r='Two more courses in your main field. Economics focus needs a stats course like ECON057.'),
              G('Senior exercise', 2, 'PPE160|PPE190 PPE195')]},
}
