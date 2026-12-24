"""
Bank resep komedi Amerika untuk Max Attacks!

Isinya BUKAN lelucon milik orang lain, tapi:
- TROPES  : situasi keluarga sehari-hari yang dikenal hampir semua orang Amerika/Eropa
            (milik umum, tidak dimiliki komedian mana pun);
- TECHNIQUES: teknik dasar menulis komedi;
- HOOKS   : cara membuka video di detik pertama;
- TITLE_FRAMES: pola judul "relatable" yang sering dipakai Shorts keluarga yang viral
            ("When your dad...", "Mom vs Dad when...", "POV: ...").

generate_story.pick_format() memilih satu dari tiap daftar secara bergiliran
(yang paling jarang dipakai di riwayat), jadi tiap hari resepnya berbeda.
"""

TROPES = [
    # --- Dad (Gary) ---
    "Dad guards the thermostat like it's a bank vault",
    "Dad says 'we have food at home' when the kids want fast food",
    "Dad falls asleep on the couch but swears he was 'just resting his eyes' and watching the game",
    "Dad refuses to ask for directions or read the instructions",
    "Dad gets way too excited about the grill, the lawn, or a new power tool",
    "Dad tells a terrible dad joke and waits for applause",
    "Dad pretends he knows how to fix something and makes it worse",
    "Dad has one 'cool dad' moment that goes horribly wrong",
    "Dad turns off every light in the house and asks if we own the power company",
    "Dad's 'quick five-minute' errand at the hardware store takes four hours",
    # --- Mom (Linda) ---
    "Mom finds the thing you 'looked everywhere' for in two seconds",
    "Mom's 'we'll see' really means no",
    "Mom says 'I'm not mad, I'm disappointed' and it's worse than yelling",
    "Mom uses your full name and everyone freezes",
    "Mom knows exactly what you did before you say a word",
    "Mom cleans the whole house in a panic because guests are coming",
    "Mom's phone voice is suddenly super sweet, then switches back instantly",
    # --- Max & kids ---
    "Max says 'five more minutes' about bedtime or video games",
    "Max claims he's 'too sick' for school until the snow day is announced",
    "Max is starving at dinner but full the moment vegetables appear, yet has room for dessert",
    "Max 'cleans' his room by shoving everything under the bed or in the closet",
    "Max asks a hundred 'why' questions to delay bedtime",
    "Max is a perfect angel in front of guests and a menace when they leave",
    "Max and Leo build a 'genius' plan that falls apart in seconds",
    "Max blames the dog for something obviously he did",
    "Max discovers the parents' secret snack stash",
    "Max's screen time runs out at the worst possible moment of his game",
    "Max says 'I didn't do it' before anyone even asked",
    # --- family life ---
    "the family road trip: 'are we there yet?' and Dad refusing to stop for bathrooms",
    "the family group photo where someone always ruins it",
    "parents spelling words out so the kids won't understand, and the kid spells back",
    "the kids are dead silent: parents know something terrible is happening",
    "grandma visiting and spoiling Max, breaking every house rule",
    "the Wi-Fi goes down and the family has to talk to each other",
    "the last slice of pizza standoff",
    "the TV remote is missing and the whole family turns into detectives",
    "parent-teacher conference where Ms. Pickett says what Max really does in class",
    "the dog gets better treatment than Dad",
    "neighbor Brad makes Gary look bad without even trying",
    "a birthday surprise that everyone keeps almost spoiling",
]

TECHNIQUES = [
    "RULE OF THREE: two normal items, the third one is absurd",
    "ESCALATION: a tiny problem is treated like a world disaster, getting bigger each line",
    "ROLE REVERSAL: the kid acts like the parent and the parent acts like the kid",
    "CALLBACK: something said in the first line comes back as the punchline",
    "DRAMATIC IRONY: the viewer knows something a character doesn't",
    "SAY ONE THING, DO ANOTHER: a character swears they won't, then instantly does",
    "LITERAL MISUNDERSTANDING: someone (often Leo) takes an expression literally",
    "THE CONFIDENT EXPERT: someone acts like a total expert and is completely wrong",
]

HOOKS = [
    "SHOCKING STATEMENT: the first line is an absurd fact said calmly (e.g. 'Dad, I sold your recliner.')",
    "CAUGHT RED-HANDED: open at the exact second someone gets caught, with a big reaction",
    "PANIC: a character opens already panicking about something tiny, with an action (fall/headgrab/tremble)",
    "CONFESSION: the first line is a guilty confession that makes you need to know more",
    "BOLD CHALLENGE: a bet or dare in the first line ('Bet you can't last one hour without your phone.')",
    "WRONG REACTION: something big happens and a character reacts in the funniest wrong way",
]

TITLE_FRAMES = [
    "When your dad ...",
    "When your mom ...",
    "Mom vs Dad when ...",
    "Every dad when ...",
    "POV: ...",
    "Kids when ... / Parents when ...",
    "Dads be like ...",
    "Nobody: ... Max: ...",
]

# Kata/tema yang sudah terlalu sering dipakai. Naskah yang memuatnya ditolak otomatis
# supaya AI berhenti mengulang pola lama.
BANNED_PHRASES = [
    "technically",
    "fine print",
    "loophole",
    "monetiz",
    "invoice",
    "shareholder",
    "merger",
    "middle management",
    "operational",
    "microtransaction",
    "cookie",
    "bribe",
    "pay you",
]
