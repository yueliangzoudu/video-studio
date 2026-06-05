import base64

with open("_orig_client.b64", "r", encoding="utf-8-sig") as f:
    client = base64.b64decode(f.read().strip()).decode("utf-8-sig")

# Add useEffect for animation delay on mount
anim_hook = '\n  // Animation mount delay\n  const [mounted, setMounted] = useState(false);\n  useEffect(() => { setMounted(true); }, []);\n'

client = client.replace(
    "  const [showConfirm, setShowConfirm] = useState(false);",
    "  const [showConfirm, setShowConfirm] = useState(false);" + anim_hook
)

# Add animate-fade-in-up to main container and tab content
client = client.replace(
    "<div className="min-h-screen bg-black/40 text-white p-24">",
    "<div className="min-h-screen bg-black/40 text-white p-4 md:p-24">"
)
client = client.replace(
    '<div className="max-w-2xl mx-auto">',
    '<div className="max-w-2xl mx-auto animate-scale-in">'
)
client = client.replace(
    '  return (\n    <div className="min-h-screen',
    '  return (\n    <div className="min-h-screen'
)

# Add animation class to tab content areas
client = client.replace(
    '        {activeTab === 0 && (',
    '        {activeTab === 0 && (\n          <div className={\'' + '\'' + 'animate-fade-in-up\' + '\'' + ' + (mounted ? '\'' + '\' : '\'' + 'opacity-0\' + '\' + ')>'
)

# Actually let's do this more carefully with line-by-line approach
lines = client.split('\n')
out = []
for i, line in enumerate(lines):
    out.append(line)
    # Add animation wrapper after tab content open
    if 'activeTab === 0 && (' in line:
        out.append('          <div className={"animate-fade-in-up"}>')
    elif 'activeTab === 1 && (' in line:
        out.append('          <div className={"animate-fade-in-up"}>')
    elif 'activeTab === 2 && (' in line:
        out.append('          <div className={"animate-fade-in-up"}>')
    # Close the animation div before closing tab div
    if line.strip() == '        )' and i > 0 and 'activeTab' in lines[i-1]:
        pass  # skip this, the closing ) is correct
    if line.strip() == ')' and i > 0 and ('activeTab' in lines[i-1] or 'activeTab' in lines[i-2]):
        pass

result = '\n'.join(out)

# Find the tab content areas and wrap them properly
# The pattern is: {activeTab === X && (\n  <div className="...">
# So we need to add animation class to that inner div

# Simpler: just add the animation class to the main content divs
result = result.replace(
    '<div className="bg-white/5 rounded-2xl p-4 border border-white/10 mb-4">',
    '<div className="bg-white/5 rounded-2xl p-4 border border-white/10 mb-4 animate-fade-in-up">'
)

with open("src/app/orders/[token]/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(result)

print("Client animations added!")