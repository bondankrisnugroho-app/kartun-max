"""Cerita cadangan (dipakai kalau Gemini error) + contoh format untuk AI."""
import json

STORIES = json.loads(r'''{
 "001_recliner.json": {
  "title": "Max Sold Dad's Recliner",
  "topic": "Max sells Dad's favorite chair online",
  "scenes": [
   {
    "bg": "living_room",
    "cast": [
     "dad",
     "max"
    ],
    "lines": [
     {
      "who": "dad",
      "text": "Max! Where is my recliner?!",
      "emotion": "shocked",
      "pose": "up",
      "sfx": "gasp",
      "zoom": true
     },
     {
      "who": "max",
      "text": "Okay. I have good news and bad news.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "dad",
      "text": "Bad news. Now.",
      "emotion": "angry",
      "pose": "hips"
     },
     {
      "who": "max",
      "text": "I sold your chair online.",
      "emotion": "neutral",
      "pose": "idle",
      "react": {
       "dad": "shocked"
      }
     },
     {
      "who": "dad",
      "text": "You did WHAT?!",
      "emotion": "shocked",
      "pose": "up",
      "sfx": "crash",
      "action": "shake"
     },
     {
      "who": "max",
      "text": "Good news! I got eighty bucks and a trampoline!",
      "emotion": "happy",
      "pose": "point",
      "sfx": "boing",
      "action": "jump"
     },
     {
      "who": "dad",
      "text": "That chair knew the shape of my soul, Max.",
      "emotion": "sad",
      "pose": "idle",
      "sfx": "slide_down"
     }
    ]
   },
   {
    "bg": "kitchen",
    "cast": [
     "dad",
     "mom",
     "max"
    ],
    "lines": [
     {
      "who": "mom",
      "text": "Gary, relax. I'm the one who bought it.",
      "emotion": "smug",
      "pose": "hips",
      "sfx": "whoosh"
     },
     {
      "who": "dad",
      "text": "Linda?! You bought my chair... from our son?!",
      "emotion": "shocked",
      "pose": "point",
      "zoom": true
     },
     {
      "who": "mom",
      "text": "He gave me the family discount. Eighty bucks.",
      "emotion": "happy",
      "pose": "idle"
     },
     {
      "who": "dad",
      "text": "So we lost eighty dollars AND a chair!",
      "emotion": "angry",
      "pose": "hips",
      "react": {
       "max": "smug",
       "mom": "happy"
      }
     },
     {
      "who": "max",
      "text": "Correct. Welcome to capitalism, Dad.",
      "emotion": "smug",
      "pose": "point",
      "sfx": "rimshot",
      "zoom": true
     }
    ]
   }
  ],
  "youtube": {
   "title": "My Kid Sold Dad's Recliner 😂 #shorts #cartoon",
   "description": "Max had a business idea. Dad did not approve. Mom had other plans. 😂\n\n#cartoon #funny #animation #family #shorts",
   "tags": [
    "cartoon",
    "funny cartoon",
    "animation",
    "family comedy",
    "shorts",
    "funny shorts"
   ]
  }
 },
 "002_smart_fridge.json": {
  "title": "Max Hacked The Fridge",
  "topic": "Max programs the smart fridge to lock Dad out of snacks",
  "scenes": [
   {
    "bg": "kitchen",
    "cast": [
     "dad",
     "max"
    ],
    "lines": [
     {
      "who": "dad",
      "text": "Why is the fridge asking me for a password?!",
      "emotion": "shocked",
      "pose": "point",
      "sfx": "gasp",
      "zoom": true
     },
     {
      "who": "max",
      "text": "Security upgrade. You're welcome.",
      "emotion": "smug",
      "pose": "hips"
     },
     {
      "who": "dad",
      "text": "Max, I just want my cheese.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "max",
      "text": "Cheese access is a premium feature. Five dollars a month.",
      "emotion": "happy",
      "pose": "point",
      "sfx": "ding"
     },
     {
      "who": "dad",
      "text": "I am NOT paying a subscription for my own cheese!",
      "emotion": "angry",
      "pose": "hips",
      "action": "shake",
      "sfx": "crash"
     },
     {
      "who": "max",
      "text": "Then try the free plan. You get one pickle a day.",
      "emotion": "smug",
      "pose": "idle",
      "react": {
       "dad": "sad"
      }
     }
    ]
   },
   {
    "bg": "kitchen",
    "cast": [
     "dad",
     "mom",
     "max"
    ],
    "lines": [
     {
      "who": "mom",
      "text": "Gary, the password is 'I love my wife'.",
      "emotion": "smug",
      "pose": "hips",
      "sfx": "whoosh"
     },
     {
      "who": "max",
      "text": "Mom! How did you know?",
      "emotion": "shocked",
      "pose": "up",
      "zoom": true
     },
     {
      "who": "mom",
      "text": "Who do you think sold you the fridge app, sweetie?",
      "emotion": "happy",
      "pose": "point",
      "react": {
       "max": "shocked"
      }
     },
     {
      "who": "dad",
      "text": "I love my wife! I love my wife!",
      "emotion": "happy",
      "pose": "up",
      "action": "jump",
      "sfx": "boing"
     },
     {
      "who": "mom",
      "text": "Wrong. It's case sensitive.",
      "emotion": "smug",
      "pose": "idle",
      "sfx": "rimshot",
      "zoom": true
     }
    ]
   }
  ],
  "youtube": {
   "title": "My Son Put a Password on the Fridge 🧀 #shorts #cartoon",
   "description": "Dad just wanted cheese. Max had a business model. Mom had the password. 😂\n#cartoon #funny #animation #family #shorts",
   "tags": [
    "cartoon",
    "funny cartoon",
    "animation",
    "family comedy",
    "shorts",
    "smart fridge"
   ]
  }
 },
 "003_report_card.json": {
  "title": "Max Graded His Teacher",
  "topic": "Max hides his bad report card by giving Dad a report card instead",
  "scenes": [
   {
    "bg": "living_room",
    "cast": [
     "dad",
     "max"
    ],
    "lines": [
     {
      "who": "max",
      "text": "Dad, it's report card day. Here's yours.",
      "emotion": "neutral",
      "pose": "point",
      "sfx": "pop"
     },
     {
      "who": "dad",
      "text": "MY report card?!",
      "emotion": "shocked",
      "pose": "up",
      "zoom": true,
      "sfx": "gasp"
     },
     {
      "who": "max",
      "text": "Snack sharing: D minus. Dad jokes: F.",
      "emotion": "smug",
      "pose": "hips",
      "react": {
       "dad": "sad"
      }
     },
     {
      "who": "dad",
      "text": "An F?! My jokes are legendary!",
      "emotion": "angry",
      "pose": "hips",
      "action": "shake"
     },
     {
      "who": "max",
      "text": "Teacher's comment: 'Laughs at his own jokes. Alone.'",
      "emotion": "happy",
      "pose": "idle",
      "sfx": "slide_down"
     },
     {
      "who": "dad",
      "text": "Wait. Where's YOUR report card?",
      "emotion": "neutral",
      "pose": "point",
      "react": {
       "max": "shocked"
      }
     }
    ]
   },
   {
    "bg": "living_room",
    "cast": [
     "mom",
     "max"
    ],
    "lines": [
     {
      "who": "mom",
      "text": "Looking for this? It was in the cereal box.",
      "emotion": "smug",
      "pose": "hips",
      "sfx": "whoosh"
     },
     {
      "who": "max",
      "text": "That's... a very old cereal box.",
      "emotion": "sad",
      "pose": "idle"
     },
     {
      "who": "mom",
      "text": "Max, you got a C in honesty.",
      "emotion": "neutral",
      "pose": "point"
     },
     {
      "who": "max",
      "text": "Technically, that's my best grade.",
      "emotion": "smug",
      "pose": "idle",
      "sfx": "rimshot",
      "zoom": true
     }
    ]
   }
  ],
  "youtube": {
   "title": "Kid Gives His Dad a Report Card 📝 #shorts #cartoon",
   "description": "Max graded Dad before Dad could grade him. It didn't go as planned. 😂\n#cartoon #funny #animation #family #shorts",
   "tags": [
    "cartoon",
    "funny cartoon",
    "animation",
    "report card",
    "family comedy",
    "shorts"
   ]
  }
 }
}''')
