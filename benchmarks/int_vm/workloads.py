"""Paired workloads and fixed answers for the expanded native run comparison."""

SQUARE_ZZY = '''
(addnew) squares(n) {
    (zyes) i := 0;
    (zyes) total := 0;
    (while) i < n { total <- total+i*i; i <- i+1; }
    (return) total;
}
'''
SQUARE_PYTHON = '''
def squares(n):
    i = total = 0
    while i < n:
        total += i*i
        i += 1
    return total
'''

SCALES = (100, 5000, 50000)
UNICODE_INPUT = '北邮🙂|ZZY||' * 128
EXPANDED = {
    f'square-{n}': (
        SQUARE_ZZY + f'io.print(squares({n}));\n',
        SQUARE_PYTHON + f'\nprint(squares({n}))\n',
        f'{(n-1)*n*(2*n-1)//6}\n', 1, 0,
    )
    for n in SCALES
}

EXPANDED.update({
    'sorted-int-2048': ('''
(addnew) work(n) {
    (zno) values := [];
    (for) i (in) 0..<n { array.push(values, i*17%n); }
    (zno) ordered := array.sorted(values);
    io.print(ordered[0]);
    io.print(ordered[1]);
    io.print(ordered[1024]);
    io.print(ordered[n-1]);
    io.print(array.sum(ordered));
}
work(2048);
''', '''
def work(n):
    values = []
    for i in range(n):
        values.append(i*17%n)
    ordered = sorted(values)
    print(ordered[0])
    print(ordered[1])
    print(ordered[1024])
    print(ordered[n-1])
    print(sum(ordered))

work(2048)
''', '0\n1\n1024\n2047\n2096128\n', 0, 0),
    'unicode-20': ('''
(addnew) work(source) {
    (zyes) total := 0;
    (for) i (in) 0..<20 {
        (zno) parts := text.split(source, "|");
        (zno) joined := text.join(parts, "/");
        (zno) edited := text.replace("北邮", "ZZY", joined);
        total <- total+len(parts)+len(edited);
    }
    io.print(total);
}
''' + f'work("{UNICODE_INPUT}");\n', '''
def work(source):
    total = 0
    for i in range(20):
        parts = source.split("|")
        joined = "/".join(parts)
        edited = joined.replace("北邮", "ZZY")
        total += len(parts)+len(edited)
    print(total)

''' + f'work("{UNICODE_INPUT}")\n', '33300\n', 0, 0),
    'float-10000': ('''
(addnew) work(n) {
    (zyes) i := 0;
    (zyes) total := 0.0;
    (while) i < n { total <- total+i*0.125; i <- i+1; }
    (zif?:) total == 6249375.0 { io.print("6249375"); }
    (zzyf:) { io.print("wrong sum"); }
}
work(10000);
''', '''
def work(n):
    i, total = 0, 0.0
    while i < n:
        total += i*0.125
        i += 1
    if total == 6249375.0:
        print("6249375")
    else:
        print("wrong sum")

work(10000)
''', '6249375\n', 0, 0),
    'mixed-32-batches': (SQUARE_ZZY + '''
(addnew) report() {
    (zyes) i := 0;
    (zyes) total := 0;
    (while) i < 32 { total <- total+squares(400+i); i <- i+1; }
    io.print(text.join(["计算","完毕"],":"));
    io.print(total);
}
report();
''', SQUARE_PYTHON + '''
def report():
    i = total = 0
    while i < 32:
        total += squares(400+i)
        i += 1
    print(":".join(["计算", "完毕"]))
    print(total)

report()
''', '计算:完毕\n763513680\n', 32, 0),
})
