"""Episode panjang cadangan (dipakai kalau Gemini error)."""
import json

EPISODES = json.loads(r'''{
 "ep_rent_a_dad.json": {
  "title": "Rent-A-Dad",
  "thumbnail_text": "I Rented My Dad",
  "topic": "Max rents Dad out as a gardener during the street lawn contest",
  "scenes": [
   {
    "bg": "living_room",
    "cast": [
     "dad",
     "max",
     "biscuit"
    ],
    "lines": [
     {
      "who": "dad",
      "text": "This is it, Max. This Saturday, I finally beat Brad.",
      "emotion": "happy",
      "pose": "up",
      "sfx": "ding"
     },
     {
      "who": "max",
      "text": "Beat him at what? Push-ups? Smiling? Being liked?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "The Neighborhood Lawn Contest! Best lawn on Maple Street wins a trophy.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "max",
      "text": "Dad, you once lost a staring contest to a goldfish.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "That goldfish cheated. It doesn't even have eyelids.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "What is your budget for this lawn project?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Zero dollars and a lot of passion.",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "max",
      "text": "So, zero dollars.",
      "emotion": "smug",
      "pose": "hips",
      "zoom": true
     },
     {
      "who": "biscuit",
      "text": "Woof!",
      "emotion": "happy",
      "pose": "up",
      "react": {
       "dad": "happy"
      }
     },
     {
      "who": "dad",
      "text": "See? Biscuit believes in me.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Biscuit also believes the vacuum cleaner is a monster.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Brad has had the best lawn for nine years. Nine!",
      "emotion": "angry",
      "pose": "point"
     },
     {
      "who": "dad",
      "text": "Every morning he waves at me. With his perfect teeth.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "max",
      "text": "Leave it to me, Dad. I'll handle the strategy.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "You'd help me? For free?",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Free is a strong word. Let's call it a family discount.",
      "emotion": "smug",
      "pose": "idle",
      "sfx": "rimshot",
      "zoom": true
     }
    ]
   },
   {
    "bg": "front_yard",
    "cast": [
     "dad",
     "brad",
     "max",
     "biscuit"
    ],
    "lines": [
     {
      "who": "brad",
      "text": "Gary! Buddy! Beautiful morning for lawn care, huh?",
      "emotion": "happy",
      "pose": "up",
      "sfx": "pop"
     },
     {
      "who": "dad",
      "text": "Morning, Brad. Nice grass. I guess.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "Thanks, buddy! I trim it with tiny scissors. Every blade.",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "dad",
      "text": "Every blade? By hand?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "brad",
      "text": "Twice a day. Plus I read it bedtime stories.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "biscuit",
      "text": "Woof woof!",
      "emotion": "angry",
      "pose": "idle",
      "react": {
       "brad": "shocked"
      }
     },
     {
      "who": "brad",
      "text": "Ha! Your dog loves me, Gary!",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "He doesn't. He wants to bury you next to his bone.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "Want some lawn tips, buddy? Free of charge!",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "dad",
      "text": "I don't need tips. I have a secret weapon.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "brad",
      "text": "Ooh! What is it?",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Him.",
      "emotion": "neutral",
      "pose": "point",
      "react": {
       "max": "smug"
      }
     },
     {
      "who": "max",
      "text": "Max. Consultant. My rates are very reasonable.",
      "emotion": "smug",
      "pose": "hips",
      "zoom": true
     },
     {
      "who": "brad",
      "text": "Adorable! Good luck, buddy. You'll need it!",
      "emotion": "happy",
      "pose": "up",
      "sfx": "boing",
      "action": "jump"
     },
     {
      "who": "dad",
      "text": "He said good luck like it was a medical diagnosis.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Relax, Dad. The best revenge is a better lawn.",
      "emotion": "smug",
      "pose": "idle",
      "sfx": "rimshot"
     }
    ]
   },
   {
    "bg": "park",
    "cast": [
     "brad",
     "dad",
     "biscuit"
    ],
    "lines": [
     {
      "who": "brad",
      "text": "Gary! Buddy! Joining my morning run?",
      "emotion": "happy",
      "pose": "up",
      "sfx": "whoosh"
     },
     {
      "who": "dad",
      "text": "I'm walking the dog. Walking is a run that respects itself.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "I run ten miles before breakfast. Then I iron my grass.",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "dad",
      "text": "You iron your grass?",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "Low heat. Steam setting. Very gentle.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "biscuit",
      "text": "Woof!",
      "emotion": "angry",
      "pose": "idle",
      "react": {
       "brad": "happy"
      }
     },
     {
      "who": "brad",
      "text": "Ha! Biscuit wants to race me!",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Biscuit wants your sandwich. He's been staring at it for a mile.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "Hey, buddy, why compete? Let's be lawn friends!",
      "emotion": "happy",
      "pose": "up"
     },
     {
      "who": "dad",
      "text": "Brad, there are no lawn friends. There are only lawn winners.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "brad",
      "text": "Wow. That's intense, Gary.",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "And this year, the winner is me.",
      "emotion": "smug",
      "pose": "point",
      "zoom": true
     },
     {
      "who": "brad",
      "text": "Love the energy! I've won nine years in a row, but love it!",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Why does everything he says sound like a hug and a punch?",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "Gotta run, buddy! My lawn needs its afternoon compliment!",
      "emotion": "happy",
      "pose": "up",
      "sfx": "boing",
      "action": "jump"
     },
     {
      "who": "dad",
      "text": "Biscuit, if you bite him, I'll pretend I didn't see it.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "biscuit",
      "text": "Woof woof!",
      "emotion": "happy",
      "pose": "up",
      "sfx": "rimshot"
     }
    ]
   },
   {
    "bg": "bedroom",
    "cast": [
     "max",
     "leo"
    ],
    "lines": [
     {
      "who": "leo",
      "text": "Max! You texted SOS! Is it a meteor?",
      "emotion": "happy",
      "pose": "up",
      "sfx": "whoosh"
     },
     {
      "who": "max",
      "text": "Worse, Leo. It's an opportunity.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "Oh no. Not another opportunity.",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Every dad on this street hates yard work, correct?",
      "emotion": "smug",
      "pose": "point"
     },
     {
      "who": "leo",
      "text": "My dad says mowing is the reason he has gray hair.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "So we rent them a dad who loves yard work.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "leo",
      "text": "Whose dad loves yard work?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "max",
      "text": "Mine. This week, he is obsessed with grass.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "Does he know you're renting him?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Telling him would be bad for his motivation.",
      "emotion": "smug",
      "pose": "idle",
      "zoom": true
     },
     {
      "who": "max",
      "text": "I present: Rent-A-Dad. Twenty dollars an hour.",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "leo",
      "text": "Rent-A-Dad! What's my job?",
      "emotion": "happy",
      "pose": "up"
     },
     {
      "who": "max",
      "text": "You are Head of Clipboards. You hold the clipboard.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "Do I get paid?",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Three cookies per shift. Plus dental, if the cookies are soft.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "Deal! I love benefits!",
      "emotion": "happy",
      "pose": "up",
      "sfx": "ding"
     },
     {
      "who": "max",
      "text": "Excellent. Our first client just booked. A Mister B.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "Mister B? That could be anyone.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Exactly. That's what makes it a mystery.",
      "emotion": "smug",
      "pose": "hips",
      "sfx": "rimshot",
      "zoom": true
     }
    ]
   },
   {
    "bg": "kitchen",
    "cast": [
     "mom",
     "dad",
     "max"
    ],
    "lines": [
     {
      "who": "mom",
      "text": "Gary, you're awake before nine. Are you sick?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Linda, I'm in training! Max signed me up for Lawn Camp!",
      "emotion": "happy",
      "pose": "up"
     },
     {
      "who": "mom",
      "text": "Lawn Camp. Interesting. Where is Lawn Camp?",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "It's a very exclusive location. Very close by.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "How much does Lawn Camp cost, sweetie?",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "max",
      "text": "For Dad? Nothing. It actually pays.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "See? It pays! My son is a genius!",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "mom",
      "text": "A camp that pays you. To work. On grass.",
      "emotion": "neutral",
      "pose": "idle",
      "zoom": true
     },
     {
      "who": "dad",
      "text": "When you say it slowly, it sounds weird.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "Max, look at me. Is this a job?",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Technically, it's an experience with compensation.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "mom",
      "text": "Wonderful. I'd like ten percent.",
      "emotion": "happy",
      "pose": "idle",
      "react": {
       "max": "shocked"
      }
     },
     {
      "who": "max",
      "text": "For what?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "mom",
      "text": "For not telling your father. It's called a silence fee.",
      "emotion": "smug",
      "pose": "idle",
      "sfx": "rimshot"
     },
     {
      "who": "dad",
      "text": "Wait, what am I not being told?",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "Nothing, honey. Enjoy camp. Wear sunscreen.",
      "emotion": "happy",
      "pose": "idle"
     }
    ]
   },
   {
    "bg": "front_yard",
    "cast": [
     "dad",
     "leo",
     "brad"
    ],
    "lines": [
     {
      "who": "dad",
      "text": "Leo? Why are you here? Where's Lawn Camp?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "You're standing in it, Mister Gary!",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "This is Brad's yard!",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "leo",
      "text": "Head of Clipboards says: mow the left side first.",
      "emotion": "neutral",
      "pose": "point"
     },
     {
      "who": "brad",
      "text": "Gary! Buddy! You're my Rent-A-Dad? This is amazing!",
      "emotion": "happy",
      "pose": "up",
      "sfx": "gasp"
     },
     {
      "who": "dad",
      "text": "I'm your what?",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "Twenty bucks an hour! Best deal on Maple Street!",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "dad",
      "text": "Leo. Explain. Now.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "leo",
      "text": "It's training! You learn grass by touching grass!",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "That actually sounds like something Max would say.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "He told me to say it in a mysterious voice.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "brad",
      "text": "Don't forget the edges, buddy. I like them sharp.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "I'm making my enemy's lawn more beautiful.",
      "emotion": "angry",
      "pose": "idle",
      "zoom": true
     },
     {
      "who": "leo",
      "text": "Think of it as studying the competition!",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Fine. But I'm mowing it angrily.",
      "emotion": "sad",
      "pose": "idle",
      "sfx": "crash",
      "action": "shake"
     },
     {
      "who": "brad",
      "text": "Ooh, angry mowing! Very good for the stripes!",
      "emotion": "happy",
      "pose": "up",
      "sfx": "rimshot"
     }
    ]
   },
   {
    "bg": "classroom",
    "cast": [
     "pickett",
     "max",
     "leo"
    ],
    "lines": [
     {
      "who": "pickett",
      "text": "Business presentations. Max, you're first. Try to be legal.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Thank you, Ms. Pickett. I give you: Rent-A-Dad.",
      "emotion": "smug",
      "pose": "point"
     },
     {
      "who": "pickett",
      "text": "Rent. A. Dad.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Demand is huge. Profits are up three hundred percent.",
      "emotion": "happy",
      "pose": "up"
     },
     {
      "who": "pickett",
      "text": "From what?",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "From zero. Any number looks great next to zero.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "I'm Head of Clipboards! I get cookies!",
      "emotion": "happy",
      "pose": "up",
      "action": "jump"
     },
     {
      "who": "pickett",
      "text": "Leo, who is the dad being rented?",
      "emotion": "neutral",
      "pose": "point"
     },
     {
      "who": "max",
      "text": "That's confidential information.",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "It's his dad! He's mowing Mister Brad's lawn right now!",
      "emotion": "happy",
      "pose": "idle",
      "sfx": "gasp"
     },
     {
      "who": "max",
      "text": "Leo. We talked about confidential.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "I thought confidential was a type of cookie.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "How interesting. I happen to be the judge of Saturday's Lawn Contest.",
      "emotion": "smug",
      "pose": "hips",
      "zoom": true
     },
     {
      "who": "max",
      "text": "You? Why?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "pickett",
      "text": "Nobody else wanted to look at grass for four hours.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "Rule one: every owner must care for his own lawn.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Is there a rule two?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "Yes. I always find out. Grade: C minus.",
      "emotion": "smug",
      "pose": "idle",
      "sfx": "rimshot"
     }
    ]
   },
   {
    "bg": "backyard",
    "cast": [
     "dad",
     "mom",
     "biscuit"
    ],
    "lines": [
     {
      "who": "dad",
      "text": "Linda, I mowed Brad's lawn for six hours.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "I know, sweetie. I watched from the window with popcorn.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "And our lawn? It looks like a swamp grew a beard.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "mom",
      "text": "Actually, I've been working on our backyard.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "You? When?",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "Every day while you napped. So, every day.",
      "emotion": "neutral",
      "pose": "idle",
      "zoom": true
     },
     {
      "who": "biscuit",
      "text": "Woof!",
      "emotion": "happy",
      "pose": "up",
      "react": {
       "dad": "shocked"
      }
     },
     {
      "who": "dad",
      "text": "And what is Biscuit doing?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "He's my assistant. He digs the holes.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "We have holes now?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "mom",
      "text": "We have design. I entered the contest. Backyard category.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "You're competing against me?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "mom",
      "text": "No, honey. You're competing against Brad. I'm competing to win.",
      "emotion": "smug",
      "pose": "hips",
      "sfx": "rimshot"
     },
     {
      "who": "dad",
      "text": "My own wife. And my own dog.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "biscuit",
      "text": "Woof woof.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Don't take that tone with me, Biscuit.",
      "emotion": "sad",
      "pose": "idle"
     }
    ]
   },
   {
    "bg": "living_room",
    "cast": [
     "dad",
     "max",
     "mom"
    ],
    "lines": [
     {
      "who": "dad",
      "text": "Big day tomorrow, Max. How is our strategy?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "There have been some small changes in the market.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "What market? It's grass.",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Everything is a market, Dad. Grass is just green money.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "mom",
      "text": "Your father mowed Brad's lawn all week, sweetie. It looks incredible.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Because I did it! I'm basically Brad's lawn now!",
      "emotion": "angry",
      "pose": "up"
     },
     {
      "who": "max",
      "text": "Look on the bright side. You're in amazing shape.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "My back makes a sound like a bag of chips.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "Max, did you tell Dad who the judge is?",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "Who is the judge?",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "My teacher. Ms. Pickett. She knows everything.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "The woman who gave me detention at a parent-teacher meeting?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "mom",
      "text": "You did fall asleep during the meeting, honey.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "It was a very comfortable chair.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Don't worry. I have a plan B.",
      "emotion": "smug",
      "pose": "point"
     },
     {
      "who": "mom",
      "text": "And what's plan B?",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Plan B is praying Ms. Pickett has allergies to grass.",
      "emotion": "neutral",
      "pose": "idle",
      "sfx": "rimshot",
      "zoom": true
     },
     {
      "who": "mom",
      "text": "Good night, boys. I have a big day tomorrow too.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "dad",
      "text": "Why do you have a big day?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "No reason. Sleep well, losers. I mean, lovers.",
      "emotion": "happy",
      "pose": "idle",
      "sfx": "slide_up"
     }
    ]
   },
   {
    "bg": "front_yard",
    "cast": [
     "brad",
     "dad",
     "pickett",
     "max"
    ],
    "lines": [
     {
      "who": "pickett",
      "text": "Welcome to the Maple Street Lawn Contest. Please hold your applause.",
      "emotion": "neutral",
      "pose": "idle",
      "sfx": "ding"
     },
     {
      "who": "brad",
      "text": "Ms. Pickett! Look at this lawn! Every blade, perfect!",
      "emotion": "happy",
      "pose": "up"
     },
     {
      "who": "pickett",
      "text": "Very impressive. Who mowed it?",
      "emotion": "neutral",
      "pose": "point"
     },
     {
      "who": "brad",
      "text": "Gary did! I rented him! Best twenty bucks ever, buddy!",
      "emotion": "happy",
      "pose": "point",
      "react": {
       "dad": "sad"
      }
     },
     {
      "who": "pickett",
      "text": "Rule one. Owners must care for their own lawns.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "brad",
      "text": "But I read it bedtime stories!",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "pickett",
      "text": "Disqualified.",
      "emotion": "neutral",
      "pose": "idle",
      "sfx": "crash",
      "zoom": true
     },
     {
      "who": "dad",
      "text": "Brad is disqualified? Brad never loses!",
      "emotion": "happy",
      "pose": "up"
     },
     {
      "who": "max",
      "text": "Technically, I just made Brad lose. You're welcome.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "Gary. Your lawn, please.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "It has... character.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "It has a shopping cart in it.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "That's been there since summer.",
      "emotion": "shocked",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "Disqualified for being a swamp.",
      "emotion": "smug",
      "pose": "idle",
      "sfx": "slide_down"
     },
     {
      "who": "dad",
      "text": "So nobody wins?",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "One entry left. The backyard category.",
      "emotion": "neutral",
      "pose": "idle",
      "sfx": "gasp"
     }
    ]
   },
   {
    "bg": "supermarket",
    "cast": [
     "max",
     "leo"
    ],
    "lines": [
     {
      "who": "leo",
      "text": "We're rich! How much did Rent-A-Dad make?",
      "emotion": "happy",
      "pose": "up"
     },
     {
      "who": "max",
      "text": "Six hours times twenty dollars. One hundred twenty.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "We can buy a mountain of cookies!",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "max",
      "text": "Minus Mom's ten percent silence fee.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "One hundred eight.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Minus Mom's management fee. Minus Mom's sunscreen fee.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "What's left?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "max",
      "text": "Four dollars and a coupon for socks.",
      "emotion": "sad",
      "pose": "idle",
      "zoom": true,
      "sfx": "slide_down"
     },
     {
      "who": "leo",
      "text": "Do the socks come with cookies?",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Leo, I've been outplayed. By my own mother.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "leo",
      "text": "Can I still be Head of Clipboards?",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Leo, you are Head of Everything. The pay is still three cookies.",
      "emotion": "smug",
      "pose": "hips",
      "sfx": "rimshot"
     }
    ]
   },
   {
    "bg": "backyard",
    "cast": [
     "pickett",
     "mom",
     "dad",
     "max",
     "biscuit"
    ],
    "lines": [
     {
      "who": "pickett",
      "text": "Mrs. Linda. Explain this backyard.",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "It's a zen garden. Every hole represents inner peace.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "And who dug the holes?",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "biscuit",
      "text": "Woof!",
      "emotion": "happy",
      "pose": "up",
      "react": {
       "pickett": "happy"
      }
     },
     {
      "who": "pickett",
      "text": "A dog doing his own yard work. Rule one, followed perfectly.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "pickett",
      "text": "The winner of the Maple Street Lawn Contest is... Linda!",
      "emotion": "happy",
      "pose": "up",
      "sfx": "ding",
      "zoom": true
     },
     {
      "who": "dad",
      "text": "Linda won? I trained all week!",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "mom",
      "text": "You trained on Brad's lawn, honey.",
      "emotion": "smug",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Mom, I demand a commission. I created this whole situation.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "mom",
      "text": "Technically, sweetie, I hired you.",
      "emotion": "smug",
      "pose": "idle",
      "react": {
       "max": "shocked"
      }
     },
     {
      "who": "max",
      "text": "When?",
      "emotion": "shocked",
      "pose": "up"
     },
     {
      "who": "mom",
      "text": "The moment I let you think it was your idea.",
      "emotion": "smug",
      "pose": "idle",
      "zoom": true
     },
     {
      "who": "dad",
      "text": "So who gets the trophy money?",
      "emotion": "neutral",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "Head of Security.",
      "emotion": "happy",
      "pose": "point"
     },
     {
      "who": "biscuit",
      "text": "Woof.",
      "emotion": "smug",
      "pose": "idle",
      "zoom": true
     },
     {
      "who": "dad",
      "text": "The dog is getting paid?!",
      "emotion": "shocked",
      "pose": "up",
      "sfx": "rimshot",
      "action": "shake"
     }
    ]
   }
  ],
  "youtube": {
   "title": "My Son RENTED Me to the Neighbor 😂 | Max Attacks! Full Episode",
   "description": "Dad wants to beat perfect neighbor Brad in the lawn contest. Max has a business idea. Mom has a better one. And Biscuit? Biscuit gets paid.\n\nNew full episodes every Tuesday & Friday!\n\n#cartoon #animation #funnycartoon #familycomedy #sitcom",
   "tags": [
    "cartoon",
    "funny cartoon",
    "animation",
    "animated sitcom",
    "family comedy",
    "cartoon full episode",
    "Max Attacks",
    "funny animation",
    "comedy cartoon",
    "sitcom"
   ]
  },
  "review": {
   "total": null,
   "lolos": true,
   "ringkasan": "Dad ingin mengalahkan tetangganya, Brad, di lomba halaman terbaik. Max diam-diam 'menyewakan' Dad sebagai tukang kebun, dan pelanggan pertamanya ternyata Brad, jadi Dad merapikan halaman rivalnya sendiri. Ms. Pickett, guru Max, ternyata juri lomba: Brad didiskualifikasi karena halamannya dirapikan orang lain, dan halaman Dad didiskualifikasi karena berantakan. Pemenangnya Mom, dengan 'taman zen' yang lubang-lubangnya digali Biscuit.",
   "kenapa_lucu": "Max berbicara seperti pengacara perusahaan untuk urusan konyol, dan setiap rencananya dipatahkan Mom yang selalu selangkah lebih maju. Punchline terakhir: hadiahnya dibayarkan ke anjing.",
   "risiko": "-",
   "saran": "-"
  }
 }
}''')
