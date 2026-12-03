def bench():
    with open("records.txt", encoding="utf-8", newline="") as stream:
        content = stream.read()
    rows = total = 0
    for line in content.split("\n"):
        if line:
            fields = line.split(",")
            total += int(fields[0])
            rows += 1
    print(f"{rows},{total}")


if __name__ == "__main__":
    bench()
