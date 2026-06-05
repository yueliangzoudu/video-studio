with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    lines = f.readlines()

out = []
for i, line in enumerate(lines):
    out.append(line)
    
    # 1. Add CSV export after profit line
    if "const profit = stats.totalIncome - editors" in line:
        out.append('\n')
        out.append('  // Export to CSV\n')
        out.append('  const exportToCSV = (type: string) => {\n')
        out.append('    const orders = stats.allOrders;\n')
        out.append('    if (type === "orders") {\n')
        out.append('      const headers = "订单号,客户,类型,页数,风格,价格,状态,创建时间,截止时间,需求\\n";\n')
        out.append('      const rows = orders.map((o: any) =>\n')
        out.append('        o.id + "," + o.client + "," + o.vtype + "," + o.pages + "," + o.style + "," + o.price + "," + statuses[o.status] + "," + o.createdAt + "," + o.deadline + "," + (o.description || "").replace(/\\n/g, " ")\n')
        out.append('      ).join("\\n");\n')
        out.append('      const bom = "\\uFEFF";\n')
        out.append('      const blob = new Blob([bom + headers + rows], { type: "text/csv;charset=utf-8;" });\n')
        out.append('      const url = URL.createObjectURL(blob);\n')
        out.append('      const a = document.createElement("a");\n')
        out.append('      a.href = url;\n')
        out.append('      a.download = "orders_" + new Date().toISOString().slice(0, 10) + ".csv";\n')
        out.append('      a.click();\n')
        out.append('      URL.revokeObjectURL(url);\n')
        out.append('    } else if (type === "finance") {\n')
        out.append('      const incomeOrders = orders.filter((o: any) => o.status === 3);\n')
        out.append('      const totalIncome = incomeOrders.reduce((s: number, o: any) => s + (o.price || 0), 0);\n')
        out.append('      const totalCost = editors.filter((e: any) => e.active).reduce((s: number, e: any) => s + (e.monthIncome || 0) * 0.4, 0);\n')
        out.append('      const headers = "项目,金额\\n";\n')
        out.append('      const rows = "总收入," + totalIncome + "\\n总成本," + totalCost + "\\n利润," + (totalIncome - totalCost);\n')
        out.append('      const blob = new Blob([headers + rows], { type: "text/csv;charset=utf-8;" });\n')
        out.append('      const url = URL.createObjectURL(blob);\n')
        out.append('      const a = document.createElement("a");\n')
        out.append('      a.href = url;\n')
        out.append('      a.download = "finance_" + new Date().toISOString().slice(0, 10) + ".csv";\n')
        out.append('      a.click();\n')
        out.append('      URL.revokeObjectURL(url);\n')
        out.append('    }\n')
        out.append('  };\n')
    
    # 2. Replace {statuses[o.status]} with dropdown
    if "{statuses[o.status]}" in line and "className" in line:
        # Replace just the {statuses[o.status]} part
        line = line.replace(
            "{statuses[o.status]}",
            "<select value={o.status} onChange={e => { updateOrder(o.id, { status: parseInt(e.target.value) }); setStats(getStats()); }} className={\"text-xs px-1 py-0.5 rounded bg-white/10 border border-white/10 outline-none cursor-pointer\"} onClick={e => e.stopPropagation()}>{statuses.map((s, i) => <option key={i} value={i}>{s}</option>)}</select>"
        )
        out[-1] = line
    
    # 3. Add export button row after search/filter div
    if "</div>" in line and i > 0 and "flex gap-1" in lines[i-1] and "statusFilter" in "".join(lines[max(0,i-5):i]):
        # This is the end of the status filter buttons div
        # Check if next line is </div> (end of search row)
        if i + 1 < len(lines) and "overflow-x-auto" in lines[i+2]:
            # Insert export buttons here
            out.append("            <div className=\"flex gap-2 items-center px-4 pb-2\">\n")
            out.append("              <button onClick={() => exportToCSV(\"orders\")} className=\"px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-lg text-xs border border-cyan-500/30 hover:bg-cyan-500/30 flex items-center gap-1\"><Download className=\"w-3 h-3\" />导出订单</button>\n")
            out.append("              <button onClick={() => exportToCSV(\"finance\")} className=\"px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-lg text-xs border border-emerald-500/30 hover:bg-emerald-500/30 flex items-center gap-1\"><DollarSign className=\"w-3 h-3\" />导出财务</button>\n")
            out.append("            </div>\n")

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.writelines(out)

# 4. Add quick status change buttons
with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    c = f.read()

manual_dispatch = """              {selectedOrder.status === 0 && (
                <button onClick={() => {
                  updateOrder(selectedOrder.id, { status: 1 });
                  setStats(getStats());
                  setSelectedOrder(null);
                }} className="w-full py-2 bg-pink-500 rounded-xl text-sm font-medium">手动派单</button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}"""

new_buttons = """              {selectedOrder.status === 0 && (
                <button onClick={() => {
                  updateOrder(selectedOrder.id, { status: 1 });
                  setStats(getStats());
                  setSelectedOrder(null);
                }} className="w-full py-2 bg-pink-500 rounded-xl text-sm font-medium mb-2">手动派单</button>
              )}
              {selectedOrder.status === 1 && (
                <button onClick={() => {
                  updateOrder(selectedOrder.id, { status: 2 });
                  setStats(getStats());
                  setSelectedOrder(null);
                }} className="w-full py-2 bg-purple-500 rounded-xl text-sm font-medium mb-2">提交审核</button>
              )}
              {selectedOrder.status === 2 && (
                <button onClick={() => {
                  updateOrder(selectedOrder.id, { status: 3 });
                  setStats(getStats());
                  setSelectedOrder(null);
                }} className="w-full py-2 bg-green-500 rounded-xl text-sm font-medium mb-2">标记交付</button>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}"""

c = c.replace(manual_dispatch, new_buttons)
with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(c)

print("Admin page: All changes applied!")
print("Lines:", len(out))