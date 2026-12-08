# -*- coding: utf-8 -*-
"""English version of every spoken line, played right after the Yiddish.
Hebrew words are spelled the way the family says them (Koyhen Gudel, Koyhanim, Beis Hamikdash)."""
from content import LINES

EN = {
    "greeting": "Shulem aleichem, dear children! Get ready for an amazing adventure!",
    "intro": ("Shh... shh... listen closely, brave heroes! We are going back, long, long ago, to Yerushalayim! "
              "The Greeks burst into the Beis Hamikdash, and made all the oil impure! The great Menorah stands dark! "
              "But wait... somewhere, one tiny jug of pure oil is still hidden, sealed with the seal of the Koyhen Gudel! "
              "And YOU are the heroes who will find it! Eight exciting stages are waiting for you!"),
    "howto": ("Here is how we play! Put the phone on the table, on speaker. And remember: don't hang up until the very end! "
              "At every stage, I will give you a secret riddle. Then, here's your mission! "
              "Step one: figure out the answer. The answer is a place in your house! "
              "Step two: run there, fast, and grab the page you find! "
              "Step three: solve it! It gives you the first number, and it tells you where another page is hiding! "
              "Step number four: find the second page, and solve it too! It gives you the rest of the numbers! "
              "And finally: come back to the phone. After the ding, press the numbers, one by one, "
              "and wait for the ding after each number. "
              "Stuck? Don't worry! Just wait a little, and I'll send you hints. Are you ready? Let's go!"),
    "go_search": ("Here's your mission! Step one: figure out the answer to the riddle. It's a place in your house! "
                  "Step two: run there, and grab the page! "
                  "Step three: solve it! It gives you the first number, and tells you where the second page is hiding! "
                  "Step number four: solve the second page! "
                  "And finally: come back to the phone, and after the ding, press the whole secret code! "
                  "Remember, don't hang up! Go, go, go!"),
    "go_search_final": ("This is your final mission! Step one: figure out the answer to the riddle. That's where the jug is hidden! "
                        "Step two: run there, and grab the very last page! "
                        "Step three: each team answers its question. Each answer is one number! "
                        "And finally: come back to the phone, and after the ding, press the three numbers! Don't hang up!"),
    "hint_page2": ("Here's a hint! Did you find the first page already? Read the riddle at the bottom of the page. "
                   "It tells you where the second page is hiding! Grown-ups, you can help!"),
    "dance_intro": "And now, everybody, on your feet! Let's sing and dance! Chanukah, oy Chanukah!",
    "next_digit": "Yes! Great! Now the next number!",
    "remind": "I'm waiting for you, heroes! When you have the whole code from both pages, press the first number now!",
    "wrong_code": "Oh no, that's not quite right! Don't give up! Check both pages again, and press the code from the start, after the ding.",
    "giveup": ("Wow, what a long adventure! Take a short break, and call back when you're ready. "
               "You can press the codes you already found again. See you soon, heroes!"),
    "victory": ("Mazel tov! Mazel tov! You did it! You found the jug! The seal of the Koyhen Gudel is whole, and the oil is pure! "
                "The Koyhanim light the Menorah in the Beis Hamikdash, and now, listen to this amazing miracle: "
                "the tiny bit of oil, enough for only one day, burned for eight whole days! "
                "That's why we light Chanukah candles for eight nights! You are true heroes! A happy Chanukah!"),
    "s1_story": ("Stage one! We are standing at the giant gate of the Beis Hamikdash! The guard calls out: "
                 "whoever enters this holy place must first take off... hmm, can you guess? "
                 "Here's your riddle: We go everywhere with you, but we can't walk by ourselves. "
                 "We have a tongue, but we never talk. What are we?"),
    "s1_hint1": "Not yet? Think! What do you put on your feet before you go outside?",
    "s1_hint2": "A bigger hint! Go to the door, where the shoes are. Look carefully, maybe even inside a shoe!",
    "s2_story": ("Amazing! The first code is right! In the Beis Hamikdash, the Koyhanim learned from the holy sforim "
                 "how to guard the pure oil. Could the next clue be hiding there? Here's your riddle: "
                 "I have a back, but no hands. I have leaves, but I'm not a tree. What am I?"),
    "s2_hint1": "Not yet? Think! Where are the holy books kept in your house?",
    "s2_hint2": "A bigger hint! Go to the sforim bookcase, and look carefully between the sforim.",
    "s3_story": ("Wow, what strength! Two codes already! In the Beis Hamikdash stood a shining golden table, with twelve loaves of bread. "
                 "The Greeks turned everything upside down, but they forgot to look underneath! Here's your riddle: "
                 "I have four legs, but I never walk. Every Shabbos, the challahs are placed on me. What am I? "
                 "And remember: look underneath!"),
    "s3_hint1": "Not yet? Think! Where does the whole family eat together on Shabbos?",
    "s3_hint2": "A bigger hint! Crawl under the dining table, and look up!",
    "s4_story": ("Fantastic! Three stages done! But shh... quiet! Greek soldiers are marching outside! "
                 "We need to peek out very carefully... but from where? Here's your riddle: "
                 "Through me you can see outside, but the wind can't come in. What am I? "
                 "Watch out: from now on, the code has three numbers!"),
    "s4_hint1": "Not yet? Think! Where does the light come in from outside?",
    "s4_hint2": "A bigger hint! Go to the big window. Look on the windowsill, and behind the curtain.",
    "s5_story": ("Boruch Hashem! The Greeks didn't see you! The Koyhanim had holy vessels: golden spoons and golden bowls! "
                 "Is the clue hiding among the vessels? Here's your riddle: With me, you eat soup. "
                 "I live in a drawer with my brothers, the forks and the knives. What am I?"),
    "s5_hint1": "Not yet? Think! In which room does Mommy cook?",
    "s5_hint2": "A bigger hint! Open the kitchen drawer where the spoons are kept.",
    "s6_story": ("Five stages! You are real heroes! Now we are getting closer to the Menorah! But remember, children: "
                 "we never, ever touch fire! Here's your riddle: Every Friday night, Mommy lights candles on me, "
                 "and says a brocho. What am I? Search carefully!"),
    "s6_hint1": "Not yet? Think! Where does Mommy light the Shabbos candles?",
    "s6_hint2": "A bigger hint! Look next to the Shabbos candlesticks. But never touch any fire!",
    "s7_story": ("Six stages! Almost there! Oh no, the Greeks are coming back! Quick, we must hide somewhere soft! "
                 "Here's your riddle: You sit on me nice and soft, and under my cushions, a secret is hiding. What am I? Hurry!"),
    "s7_hint1": "Not yet? Think! Where do you sit nice and soft in the living room?",
    "s7_hint2": "A bigger hint! Lift up the sofa cushions, and look carefully underneath.",
    "s8_story": ("Seven stages! This is it, the final stage! Listen closely: the jug of pure oil is hidden, "
                 "and next to it lies the very last page, for everyone together! Each team answers its question, "
                 "and together you'll have the secret code of the Koyhen Gudel's seal! Your final riddle: "
                 "I'm full of yummy things. You open me when you're hungry, but I'm not the fridge. What am I?"),
    "s8_hint1": "Not yet? Think! Where is food kept that doesn't need to be cold?",
    "s8_hint2": "A bigger hint! Open the pantry in the kitchen, and look for a little jug with a seal!",
}
_ORD = ["one", "two", "three", "four", "five", "six", "seven", "eight"]
for _i, _w in enumerate(_ORD, 1):
    EN[f"stage_{_i}"] = f"Stage {_w} of eight!"

missing = set(LINES) - set(EN)
assert not missing, f"English missing for: {sorted(missing)}"
