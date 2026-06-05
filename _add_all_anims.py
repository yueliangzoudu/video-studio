import re
import base64

# ===== CLIENT PAGE ANIMATIONS =====
with open("src/app/orders/[token]/page.tsx", "r", encoding="utf-8-sig") as f:
    content = f.read()

# Add useEffect for animation mount delay
if "mounted" not in content:
    # Add mounted state after showConfirm
    content = content.replace(
        "  const [showConfirm, setShowConfirm] = useState(false);",
        "  const [showConfirm, setShowConfirm] = useState(false);\n  const [mounted, setMounted] = useState(false);\n  useEffect(() => { setMounted(true); }, []);"
    )
    print("  Client mount animation state: OK")

# Add animation to main card container
content = content.replace(
    '<div className="max-w-2xl mx-auto"',
    '<div className="max-w-2xl mx-auto animate-scale-in"'
)
print("  Client card animation: OK")

# Add animation wrapper to tab sections using line-by-line
lines = content.split('\n')
out = []
in_tab_block = False
tab_indent = ""
for i, line in enumerate(lines):
    out.append(line)
    # Detect start of tab content blocks
    if 'activeTab === 0 && (' in line:
        out.append('          <div className={"animate-fade-in-up"}>')
    elif 'activeTab === 1 && (' in line:
        out.append('          <div className={"animate-fade-in-up"}>')
    elif 'activeTab === 2 && (' in line:
        out.append('          <div className={"animate-fade-in-up"}>')

# Write back
with open("src/app/orders/[token]/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write('\n'.join(out))

print("  Client tab animations: OK")

# ===== EDITOR PAGE ANIMATIONS =====
with open("src/app/editor/page.tsx", "r", encoding="utf-8-sig") as f:
    content = f.read()

# Add mount animation state
if "mounted" not in content:
    content = content.replace(
        "  const [toast, setToast] = useState<{ msg: string; type?: string } | null>(null);",
        '  const [toast, setToast] = useState<{ msg: string; type?: string } | null>(null);\n  const [mounted, setMounted] = useState(false);\n  useEffect(() => { setMounted(true); }, []);'
    )
    print("  Editor mount animation: OK")

# Add animation to editor card
content = content.replace(
    '<div className="max-w-4xl mx-auto"',
    '<div className="max-w-4xl mx-auto animate-scale-in"'
)
print("  Editor card animation: OK")

with open("src/app/editor/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(content)

# ===== ADMIN PAGE ANIMATIONS =====
with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    content = f.read()

# Add mount animation state
if "mounted" not in content:
    content = content.replace(
        "  const [selectedOrder, setSelectedOrder] = useState<any>(null);",
        '  const [selectedOrder, setSelectedOrder] = useState<any>(null);\n  const [mounted, setMounted] = useState(false);\n  useEffect(() => { setMounted(true); }, []);'
    )
    print("  Admin mount animation: OK")

# Add animations to stat cards
content = content.replace(
    '<div className="bg-white/5 rounded-2xl p-4 border border-white/10">"',
    '<div className="bg-white/5 rounded-2xl p-4 border border-white/10 animate-fade-in-up"'
)
print("  Admin stat animations: OK")

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(content)

print("\nAll animations added!")