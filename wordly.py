GN = "green"
YW = "yellow"
GY = "grey"


def score(guess, answer):
    result = [GY, GY, GY, GY, GY]
    remaining = list(answer)

    for i in range(5):
        if guess[i] == answer[i]:
            result[i] = GN
            remaining[i] = None

    for i in range(5):
        if result[i] == GN:
            continue
        letter = guess[i]
        if letter in remaining:
            result[i] = YW
            remaining[remaining.index(letter)] = None

    return result