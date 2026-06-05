with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    lines = f.readlines()

# Fix line 89 (index 88) - merge duplicate className attributes
lines[88] = '    <div className={"animate-scale-in min-h-screen bg-black/50 text-white"}>\n'

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.writelines(lines)

print("Fixed admin duplicate className!")

# Also check client and editor for same issue
for fname in ["src/app/orders/[token]/page.tsx", "src/app/editor/page.tsx"]:
    with open(fname, "r", encoding="utf-8-sig") as f:
        c = f.read()
    if 'className={"' in c and c.count('className={"') > 1:
        # Check if any line has two className attributes
        for i, line in enumerate(c.split('\n')):
            if line.count('className=') > 1:
                print(f"  {fname}:{i+1} has duplicate className")
    print(f"  {fname}: checked")