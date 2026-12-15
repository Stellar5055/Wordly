# Journal for Wordly

## Day 1 - 11-12-26

I started with this at night, i worked for just over an hour, i finished the main scoring loop(like checking if a letter is green, yellow or grey), and also wrote tests for it. the logic was a bit hard to get, but i finished this much and committed

## Day 2 - 12-12-26

In the morning, i worked on stage 2 and finished this - this is the first playable version, minimal so no rich or tui yet, its simple enough. Then i did my first test - for that, i asked chatgpt to give me 100 5 letter words in the correct format, i pasted that in words.txt then tested. 

I tested all like outcomes of a game/guess, everything worked as expected till now. here is the result:
```
(Wordly) PS E:\HackClub\Wordly> python .\wordly.py 
Guess 1/6: apple'
Guess needs to be exactly 5 letters
Guess 1/6: devw8  
Only letters
Guess 1/6: ""[23
Only letters
Guess 1/6: apple
A P P L E
. . . . Y
Guess 2/6: brave
B R A V E
. . . . Y
Guess 3/6: dance
D A N C E
. . Y . Y
Guess 4/6: enjoy
E N J O Y
G G G G G
You got the word in 4 guesses!
Play again? [y/n] y
Guess 1/6: jjjjj
J J J J J
. . . . .
Guess 2/6: jjjjj
J J J J J
. . . . .
Guess 3/6: jjjjj
J J J J J
. . . . .
Guess 4/6: jjjjj
J J J J J
. . . . .
Guess 5/6: jjjjj
J J J J J
. . . . .
Guess 6/6: jjjjj
J J J J J
. . . . .
You ran out of guesses. The word was 'apple'.
Play again? [y/n]
```

Next i worked on Stage 3 which is where i started using rich. i made a simple table for the letters which is dynamically adjusted based on the number of max guesses, and each guess fills up a row with the word and the letters properly colored. after implementing, i found a visual bug and ai agent found some other bugs. the ai fixed it and im done with that now.

Then in the afternoon i mainly worked on a keyboard visual thinga s you see in wordle, where it shows you what all letters we know that status of, so if we know and can keep track of the letter statuses. this was a bit harder, i struggled on triying to centre the letters and also on making the wrong ones as in not there ones show correct color, finished this in the evening

At evening till night, i worked on stage 5, which was mainly polish, like keyboard interrupt, wordlist check, this was where i would say a V1 is complete.

Then i worked on getting a good wordlist. this i gave to my agent to do. the idea is to get an answers.txt which contains all words that can be chosen as an answer and also another allowed.txt which contains a much bigger list of words that are considered "real" wghich we are allowed to guess.

Then according to the stages etc, i was supposed to make a few new features, but i felt to fuirst work on packaging, so i setup pyinstaller then ai agent amde ci which would auto update release files of latest tag whenever i push

Then i made a timer feature where it hsows the time you took after finishing a round.


## Day 3 - 15/12/26

Now in the morning, i added a stat system - so on playing first game, the app makes a .wordly folder in the computer's user profile, so in windows, its ```C:\Users\<user>\.wordly```, and the general stats are always displayed after a game, you can also view them by running ```./wordly.exe --stats```, and this shows a more detailed stats. the stats are saved in a simple json file inside .wordly.

Then a full hint system - where after you have made 3 guesses, you can type ```?``` to get a hint (a hint reveals a character which has not been green yet), and you have 2 hints. Then i added time stuff also to stats - average time, best time and worst time (only avg shown after a game). 

Then i added a check for if a guess has been tried before, if yes then it gets rejected.

Then i asked my AI agent to plan like a decorative/ui update. i accepted plan and it finished, what it did was, firstly a centred layout - so it looks more like a game, then some styling and colors, and it also made a plane mode accesible with flags, like in case the terminal doesnt support these stylings.

Then i wrote readme myself, added an icon(some wordle logo clone i found on google) and now finsihed V1, shipping