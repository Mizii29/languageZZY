n = 10


def bench():
    source = [(i*17%13, i) for i in range(n)]
    current, target, width = source.copy(), [None]*n, 1
    while width < n:
        start = 0
        while start < n:
            mid, end = min(start+width, n), min(start+2*width, n)
            a, b = start, mid
            for pos in range(start, end):
                if b == end or (a < mid and current[a][0] <= current[b][0]):
                    target[pos] = current[a]
                    a += 1
                else:
                    target[pos] = current[b]
                    b += 1
            start = end
        current, target = target, current
        width *= 2
    if any(item[1] != i for i, item in enumerate(source)):
        return "source mutated"
    return ",".join(str(item[1]) for item in current)


if __name__ == "__main__":
    print(bench())
