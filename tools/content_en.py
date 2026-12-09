# -*- coding: utf-8 -*-
"""English version of every spoken line, played right after the Yiddish.
Hebrew words are spelled the way the family says them (Koyhen Gudel, Koyhanim, Beis Hamikdash)."""
from content import LINES

EN = {
    'greeting': 'Shulem aleichem, children!',
    'intro': 'The Yevunim made all the oil in the Beis Hamikdash impure. But one little jug of pure oil is hidden. You will find it!',
    'howto': "Here's how to play! I give you a riddle. The answer is a place in your house. There you'll find a page, and it leads you to a second page. Both pages together give you the code. Come back and press it after the ding. Don't hang up!",
    'go_search': 'Go search! Solve both pages, and come back with the code!',
    'go_search_final': 'Find the jug! Answer the three questions together, and come back with the code!',
    'hint_page2': 'Hint: the first page tells you where the second page is!',
    'dance_intro': "Now, let's dance! Chanukah, oy Chanukah!",
    'next_digit': 'Great! Next!',
    'remind': 'Got the code? Press it now!',
    'wrong_code': 'Not quite! Try again from the start, after the ding.',
    'giveup': "We've been on a long time. Call back when you're ready. Bye for now!",
    'victory': 'Mazel tov! You found the jug, and the oil is pure! The little bit of oil burned for eight whole days. A miracle! You are true heroes! Happy Chanukah!',
    's1_story': "At the gate of the Beis Hamikdash, you must take something off. Riddle: we go everywhere with you, but can't walk by ourselves. We have a tongue, but never talk. What are we?",
    's1_hint1': 'Not yet? What do you wear on your feet?',
    's1_hint2': 'Bigger hint: look by the door, where the shoes are. Maybe inside a shoe!',
    's2_story': "Well done! Riddle: I have a back, but no hands. I have leaves, but I'm not a tree. What am I?",
    's2_hint1': 'Not yet? Where are the holy books kept?',
    's2_hint2': 'Bigger hint: look between the sforim in the bookcase.',
    's3_story': 'So strong! Riddle: I have four legs, but never walk. Every Shabbos, the challahs sit on me. What am I? Look underneath!',
    's3_hint1': 'Not yet? Where does the family eat on Shabbos?',
    's3_hint2': 'Bigger hint: crawl under the dining table, and look up!',
    's4_story': "Shh, quiet! The Yevunim are outside. Riddle: through me you see outside, but the wind can't come in. What am I? From now on, the code has three numbers.",
    's4_hint1': 'Not yet? Where does light come in from outside?',
    's4_hint2': 'Bigger hint: check the big window, and behind the curtain.',
    's5_story': 'Boruch Hashem! Riddle: you eat soup with me. I live in a drawer with the forks and knives. What am I?',
    's5_hint1': 'Not yet? In which room does Mommy cook?',
    's5_hint2': 'Bigger hint: open the spoon drawer in the kitchen.',
    's6_story': 'Remember: never touch fire! Riddle: every Friday night, Mommy lights candles on me. What am I?',
    's6_hint1': 'Not yet? Where does Mommy light Shabbos candles?',
    's6_hint2': 'Bigger hint: look next to the Shabbos candlesticks. Never touch fire!',
    's7_story': 'The Yevunim are coming back, hide! Riddle: you sit on me nice and soft, and under my cushions hides a secret. What am I?',
    's7_hint1': 'Not yet? Where do you sit nice and soft?',
    's7_hint2': 'Bigger hint: lift the sofa cushions!',
    's8_story': "The last stage! Next to the jug is the last page, for everyone together. Riddle: I'm full of yummy things, and you open me when you're hungry, but I'm not the fridge. What am I?",
    's8_hint1': "Not yet? Where is food kept that doesn't need to be cold?",
    's8_hint2': 'Bigger hint: open the pantry, and look for a jug with a seal!',
}
_ORD = ["one", "two", "three", "four", "five", "six", "seven", "eight"]
for _i, _w in enumerate(_ORD, 1):
    EN[f"stage_{_i}"] = f"Stage {_w}!"

missing = set(LINES) - set(EN)
assert not missing, f"English missing for: {sorted(missing)}"
