"""
Bank khusus VIDEO 3-4 MENIT. Dipakai BERSAMA comedy_bank.py (TROPES, TECHNIQUES, BANNED_PHRASES tetap dipakai).

comedy_bank.py  = situasi keluarga + teknik lelucon (dibuat untuk Shorts 25 detik)
viewer_bank.py  = yang dibutuhkan penonton Amerika/Eropa supaya bertahan 3-4 menit:
                  mesin cerita, pertanyaan yang belum terjawab, jeda, petunjuk yang terbayar di akhir.
"""

# Mesin cerita: cara satu masalah kecil bertahan 3 menit. (kunci, penjelasan, pertanyaan yang ditahan sampai akhir)
ENGINES = [
    ("whodunit", "Something tiny was touched, eaten, moved or broken. One character interrogates the whole family like a "
                 "detective. Every suspect lies about something ELSE. The culprit hides in plain sight from scene 1.", "Who did it?"),
    ("the_lie_grows", "Someone tells one small, understandable lie. Every scene needs a bigger lie to protect the last one, until "
                      "the lie is far more work than the truth.", "When will they get caught, and by whom?"),
    ("the_bet", "Two characters bet they can go without something for one day. Both cheat immediately. The viewer sees both "
                "cheating before they do.", "Who breaks first?"),
    ("simple_job", "Dad says a job will take five minutes. Each fix breaks something new. Nobody is allowed to say 'call a "
                   "professional'.", "What will the house look like at the end?"),
    ("secret_everyone_knows", "One character guards a secret with their life. One by one we learn that everyone already knows.",
     "Who else knows?"),
    ("wrong_conclusion", "A character overhears half a sentence and believes something huge (they are moving, Dad is sick of Brad, "
                         "Max is adopted by the neighbors). They act on it with total confidence.", "When will someone explain?"),
    ("standoff", "Two people want the same last thing (slice, seat, parking spot, remote). Neither will move. The whole day "
                 "reorganizes around them.", "Who gives up?"),
    ("role_swap", "Parent and kid trade jobs for one day because each says the other has it easy. Both are humbled, one of them "
                  "is suspiciously good at it.", "Who wants their life back first?"),
    ("perfect_guest", "Someone is coming over in one hour. The family tries to look normal. Every attempt makes it worse.",
     "Will they survive the visit?"),
    ("the_new_rule", "A parent announces one simple new house rule. The kids obey it EXACTLY, literally, until the parent begs.",
     "How long until the rule is cancelled?"),
]

# Bentuk hook 3 detik pertama untuk video horizontal (penonton sudah memilih klik -> buktikan judulnya langsung).
HOOKS_MID = [
    "ACCUSATION: a calm, chilling accusation about something tiny ('Somebody touched my thermostat.')",
    "DISCOVERY: a character finds the problem on screen and names it in 5 words ('Who ate all the ribs?')",
    "ANNOUNCEMENT: a parent announces something the family will regret ('Tonight, I am cooking.')",
    "CONFESSION: a guilty, specific sentence ('Dad, do not go in the garage.')",
    "ULTIMATUM: a deadline or threat ('Nobody eats until I find it.')",
    "COUNTDOWN: something happens in minutes ('Your mother lands in one hour.')",
]

# Bentuk ending yang membuat penonton ingin menonton ulang / berkomentar.
ENDINGS = [
    "THE CLUE WAS THERE: an innocent line from scene 1-3 turns out to have been the literal truth",
    "EVERYBODY KNEW: the hero is the last person in the house to find out",
    "HE DID IT HIMSELF: the investigator is the culprit",
    "WON THE WRONG THING: the winner gets exactly what they asked for and hates it",
    "THE QUIET ONE: the character nobody suspected (Mom, Leo, Biscuit) ran the whole thing",
    "FULL CIRCLE: the last scene is the first scene again with the roles reversed",
]

# Judul untuk penonton yang BELUM kenal Max. Tanpa emoji, tanpa nama serial.
TITLE_SHAPES = [
    "Somebody Touched Dad's Thermostat",
    "Dad Said It Would Take Five Minutes",
    "We Told Dad the Truth. It Got Worse.",
    "Mom Found the Snack Drawer",
    "Nobody in This House Is Sorry",
    "The Last Slice Has Been There for Six Hours",
]

# Kebutuhan psikologis penonton -> aturan konkret. Dikirim ke penulis DAN ke panel penonton.
VIEWER_NEEDS = """
WHO IS WATCHING: a tired adult in the USA, UK or Germany, evening, on the couch or with a phone in one hand, sometimes with
kids next to them. They do not know Max. They owe us nothing. The next video is one thumb away.

WHAT THEY NEED, IN THIS ORDER:
1. PROOF (0-5 s). They clicked a promise. The first line must BE the title situation. Any delay feels like a lie.
2. RECOGNITION (5-20 s). "Oh no, that is my dad." Real, specific household truth, not a wacky premise. Specific beats big:
   "sixty-eight degrees" is funnier than "too hot".
3. ONE OPEN QUESTION (by 20 s). A single question they want answered. Never answer it before the last 20%.
4. PERMISSION TO RELAX. Nobody is cruel, nobody gets humiliated for being poor, fat, foreign or stupid. They love each other.
   The viewer must LIKE the person who loses.
5. FEELING SMART. Hide one honest clue early. When it pays off they feel clever and rewatch or comment.
6. RHYTHM, NOT NOISE. Three quick lines, then silence on a face. Constant shouting is exhausting; the quiet line gets the laugh.
   At most one third of the lines may be angry or shocked.
7. SOMETHING NEW EVERY 20-30 s. A new suspect, place, object or reversal. If a scene could be cut, cut it.
8. A WARM OR WICKED LAST LINE. End ON the laugh. No moral, no explanation, no "see you next time".

WHY THEY LEAVE: slow setup, explaining the joke, business/legal talk from a child, puns, everybody yelling, jokes about things we
cannot see, a scene that repeats the previous joke, English that sounds translated.
"""

# Panel penonton: tiap naskah dibaca oleh tiga orang ini sebelum dirender.
PANEL = [
    ("Mike, 41, Ohio", "Dad of two. Watches on the living-room TV with his kids. Laughs at dad truth, hates anything preachy. "
                       "Leaves when it feels like a kids' show."),
    ("Emma, 29, Manchester UK", "Scrolls on her phone in bed. Likes dry, understated humour. Leaves when people shout or when a "
                                "joke is explained."),
    ("Jonas, 34, Hamburg", "English is his second language. Watches with captions. Leaves when he meets slang, idioms or fast "
                           "wordplay he does not get."),
]
