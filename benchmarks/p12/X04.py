payload = "__WORDS__"


def bench():
    counts = {}
    for word in payload.split(" "):
        if word not in counts:
            counts[word] = 0
        counts[word] = counts[word] + 1
    return ",".join(str(counts.get("w" + str(i), 0)) for i in range(8))


if __name__ == "__main__":
    print(bench())
