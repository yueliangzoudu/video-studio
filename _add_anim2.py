# Add animation classes to client and editor pages
import re

# Client page
with open("src/app/orders/[token]/page.tsx", "r", encoding="utf-8-sig") as f:
    c = f.read()
# Replace the outermost content div with animation
c = c.replace(
    'max-w-2xl mx-auto',
    'max-w-2xl mx-auto'  # already there, let's find the right element
)
# Look for the first div after the header
lines = c.split('\n')
out = []
for i, line in enumerate(lines):
    out.append(line)
    if 'header className=' in line and i > 0:
        # Check previous lines for the outer card div
        pass
    if '<div className="bg-white/5 rounded-2xl p-6 border border-white/10">' in line:
        # Replace with animation class
        pass

# Actually let's just add a wrapper div at the start of the return
# Find the main content div
target = '<div className="max-w-2xl mx-auto"'
if target not in c:
    # Find the first content div
    for line in lines:
        if 'max-w' in line and 'mx-auto' in line:
            target = line.strip()
            print("Found target:", target)
            break

# Simpler: add mount animation class to the first div after return
first_div_idx = None
in_return = False
for i, line in enumerate(lines):
    if 'return (' in line:
        in_return = True
        continue
    if in_return and '<div' in line and 'className' in line and first_div_idx is None:
        first_div_idx = i
        break

if first_div_idx is not None:
    old = lines[first_div_idx]
    if 'animate-scale-in' not in old:
        lines[first_div_idx] = old.replace('<div', '<div className={"animate-scale-in"} ')
    c = '\n'.join(lines)
    print("Added animation to line", first_div_idx + 1)

with open("src/app/orders/[token]/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(c)

# Editor page
with open("src/app/editor/page.tsx", "r", encoding="utf-8-sig") as f:
    c = f.read()
lines = c.split('\n')
in_return = False
first_div_idx = None
for i, line in enumerate(lines):
    if 'return (' in line:
        in_return = True
        continue
    if in_return and '<div' in line and 'className' in line and first_div_idx is None:
        first_div_idx = i
        break
if first_div_idx is not None:
    old = lines[first_div_idx]
    if 'animate-scale-in' not in old:
        lines[first_div_idx] = old.replace('<div', '<div className={"animate-scale-in"} ')
    c = '\n'.join(lines)
    print("Editor: Added animation to line", first_div_idx + 1)

with open("src/app/editor/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(c)

# Admin page - add mount state and animation
with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    c = f.read()
lines = c.split('\n')
in_return = False
first_div_idx = None
for i, line in enumerate(lines):
    if 'return (' in line:
        in_return = True
        continue
    if in_return and '<div' in line and 'className' in line and first_div_idx is None:
        first_div_idx = i
        break
if first_div_idx is not None:
    old = lines[first_div_idx]
    if 'animate-scale-in' not in old:
        lines[first_div_idx] = old.replace('<div', '<div className={"animate-scale-in"} ')
    c = '\n'.join(lines)
    print("Admin: Added animation to line", first_div_idx + 1)

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(c)

print("Animation classes added to all pages!")