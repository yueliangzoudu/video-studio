with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    lines = f.readlines()

# Insert export buttons after line 201 (the closing </div> of the search/filter header)
# Line 201 is index 200 (0-based)
# Insert after line 201 (</div>), before line 202 (overflow-x-auto table)

insert_idx = 201  # After the </div> at line 201

new_lines = []
for i, line in enumerate(lines):
    new_lines.append(line)
    if i == insert_idx:
        # Add export buttons after the search/filter div
        new_lines.append('            <div className="flex gap-2 items-center px-4 pb-2">' + '\n')
        new_lines.append('              <button onClick={() => exportToCSV("orders")} className="px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-lg text-xs border border-cyan-500/30 hover:bg-cyan-500/30 flex items-center gap-1"><Download className="w-3 h-3" />导出订单</button>' + '\n')
        new_lines.append('              <button onClick={() => exportToCSV("finance")} className="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-lg text-xs border border-emerald-500/30 hover:bg-emerald-500/30 flex items-center gap-1"><DollarSign className="w-3 h-3" />导出财务</button>' + '\n')
        new_lines.append('            </div>' + '\n')

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.writelines(new_lines)

print("Export buttons inserted at correct location!")
print("Total lines:", len(new_lines))