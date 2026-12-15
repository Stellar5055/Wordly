# Wordly

**A wordle game made in python that runs in the terminal**

![Screenshot](DemoImage.png)

## What it is/How to play

It is a wordle clone made with python that runs in the terminal as a cli app. 

You get six attempts to guess a five-letter word randomly selected from a huge list of words (2100 words).

Just like wordle, when you guess a word, you can see the statuses of each character - they can be green for correct letter in correct position, yellow for letter present in word but not in correct position, and grey for letter not in word.

You get 2 hints which can be used after you make 3 guesses. get a hint by entering `?` in the guess box.

After a round is over, you can see data like how much guesses and time it took you, and also your general stats in short(total games played, win rate, win streak and average time). To see detailed stats, run the app from a terminal with the --stats flag.  All stats are stored in your `~/.wordly/stats.json` in a stats.json

## Features

1. Live keyboard representation showing statuses of attempted letters

2. 2 Hints available after 3 guesses over

3. Statistics stored in `~/.wordly/stats.json`

4. Timer tracking your time across games

5. Huge wordlist for answers(2100 words) and allowed guess words(7013 words)

## Try It

Download the latest release [here](https://github.com/Stellar5055/Wordly/releases/latest), or to get the repo using git and run source code:
````
git clone https://github.com/Stellar5055/Wordly.git
cd Wordly
pip install -r requirements.txt
python wordly.py
````

Other flags: `--stats` (detailed stats), `--plain` (no color), `--seed WORD` (start with a specific word), `--version`.

## Notes:

I built this to learn more on wordlists, filtering etc, and also rich. I made this mostly myslef with ai help for guidance, finding bugs and fixing, and also collecting the huge wordlists. i used 2 agent sessions - both i exported in a readable and full format to `Agent Session files/` in repo, please look at that too. I plan to make more updates and features and then ship again in the future, but this is what i have for V1.