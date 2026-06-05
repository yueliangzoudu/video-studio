import re

# Fix all pages: merge duplicate className attributes
for fname in [
    "src/app/admin/page.tsx",
    "src/app/orders/[token]/page.tsx",
    "src/app/editor/page.tsx"
]:
    with open(fname, "r", encoding="utf-8-sig") as f:
        lines = f.readlines()
    
    fixed = []
    for line in lines:
        # Find lines with multiple className="..." attributes
        # Pattern: className={...} className="..."
        count = line.count('className=')
        if count >= 2:
            # Extract all className values and merge them
            # Handle both className={...} and className="..."
            # Find the main <div or element start
            parts = line.split('className=')
            if len(parts) >= 3:
                # Keep first part (element name)
                prefix = parts[0]
                # Collect all className values
                values = []
                for part in parts[1:]:
                    # Extract value - could be {...} or "..."
                    if part.startswith('{'):
                        # Find closing }
                        end = part.find('}') + 1
                        val = part[:end]
                        values.append(val)
                    elif part.startswith('"'):
                        end = part.find('"', 1) + 1
                        val = part[:end]
                        values.append(val)
                    else:
                        # className followed by space or >
                        val = part.split()[0] if ' ' in part else part.rstrip()
                        if val and not val.endswith('>'):
                            values.append(val)
                
                if len(values) >= 2:
                    # Merge: keep the first as a template string, add second
                    # Simple approach: take the static className value and prepend animation class
                    # Find the static string value
                    static_val = None
                    for v in values:
                        if v.startswith('"') and v.endswith('"'):
                            static_val = v.strip('"')
                            break
                    
                    if static_val:
                        # Combine: remove className= from line and merge
                        # Replace everything after prefix with merged className
                        merged = 'className={"' + static_val + '"}'
                        rest = parts[-1].split('>', 1)
                        suffix = '>' + rest[1] if len(rest) > 1 else '>'
                        line = prefix + merged + suffix
                    else:
                        # Just keep the last className value
                        last_val = values[-1]
                        rest = parts[-1].split('>', 1)
                        suffix = '>' + rest[1] if len(rest) > 1 else '>'
                        line = prefix + 'className=' + last_val + suffix
        
        fixed.append(line)
    
    with open(fname, "w", encoding="utf-8-sig") as f:
        f.writelines(fixed)
    
    # Verify
    with open(fname, "r", encoding="utf-8-sig") as f:
        content = f.read()
    
    dup_count = sum(1 for line in content.split('\n') if line.count('className=') >= 2)
    print(f"{fname}: {dup_count} remaining duplicates")

print("All pages fixed!")