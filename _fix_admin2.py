import base64

with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    content = f.read()

# 1. Add CSV export function
csv_export = '\n'
csv_export += '  // Export to CSV\n'
csv_export += '  const exportToCSV = (type: string) => {\n'
csv_export += '    const orders = stats.allOrders;\n'
csv_export += '    if (type === "orders") {\n'
csv_export += '      const headers = "订单号,客户,类型,页数,风格,价格,状态,创建时间,截止时间,需求\\n";\n'
csv_export += '      const rows = orders.map((o: any) =>\n'
csv_export += '        o.id + "," + o.client + "," + o.vtype + "," + o.pages + "," + o.style + "," + o.price + "," + statuses[o.status] + "," + o.createdAt + "," + o.deadline + "," + (o.description || "").replace(/\\n/g, " ")\n'
csv_export += '      ).join("\\n");\n'
csv_export += '      const bom = "\\uFEFF";\n'
csv_export += '      const blob = new Blob([bom + headers + rows], { type: "text/csv;charset=utf-8;" });\n'
csv_export += '      const url = URL.createObjectURL(blob);\n'
csv_export += '      const a = document.createElement("a");\n'
csv_export += '      a.href = url;\n'
csv_export += '      a.download = "orders_" + new Date().toISOString().slice(0, 10) + ".csv";\n'
csv_export += '      a.click();\n'
csv_export += '      URL.revokeObjectURL(url);\n'
csv_export += '    } else if (type === "finance") {\n'
csv_export += '      const incomeOrders = orders.filter((o: any) => o.status === 3);\n'
csv_export += '      const totalIncome = incomeOrders.reduce((s: number, o: any) => s + (o.price || 0), 0);\n'
csv_export += '      const totalCost = editors.filter((e: any) => e.active).reduce((s: number, e: any) => s + (e.monthIncome || 0) * 0.4, 0);\n'
csv_export += '      const headers = "项目,金额\\n";\n'
csv_export += '      const rows = "总收入," + totalIncome + "\\n总成本," + totalCost + "\\n利润," + (totalIncome - totalCost);\n'
csv_export += '      const blob = new Blob([headers + rows], { type: "text/csv;charset=utf-8;" });\n'
csv_export += '      const url = URL.createObjectURL(blob);\n'
csv_export += '      const a = document.createElement("a");\n'
csv_export += '      a.href = url;\n'
csv_export += '      a.download = "finance_" + new Date().toISOString().slice(0, 10) + ".csv";\n'
csv_export += '      a.click();\n'
csv_export += '      URL.revokeObjectURL(url);\n'
csv_export += '    }\n'
csv_export += '  };\n'

profit_line = "  const profit = stats.totalIncome - editors.filter(e => e.active).reduce((s, e) => s + e.monthIncome * 0.4, 0);"
content = content.replace(profit_line, profit_line + csv_export)
print("1. CSV export added:", csv_export[:50])

# 2. Add status dropdown in table - replace the plain status text with a select
# Find: {statuses[o.status]}
old_text = "{statuses[o.status]}"
new_text = "<select value={o.status} onChange={e => { updateOrder(o.id, { status: parseInt(e.target.value) }); setStats(getStats()); }} className={\"text-xs px-1 py-0.5 rounded bg-white/10 border border-white/10 outline-none cursor-pointer\"} onClick={e => e.stopPropagation()}>{statuses.map((s, i) => <option key={i} value={i}>{s}</option>)}</select>"
content = content.replace(old_text, new_text)
print("2. Status dropdown added")

# 3. Add export buttons to orders section
# We need to find the search/filter row in the orders tab
# The search filter row starts with: <div className="flex gap-2">
# We'll insert export buttons before the search input
search_line = '            <div className="flex gap-2">'
# Find this line in the orders tab (after "订单管理" text)
orders_header_pos = content.find("订单管理")
if orders_header_pos >= 0:
    # Find the search div after this
    search_pos = content.find(search_line, orders_header_pos)
    if search_pos >= 0:
        # Find the end of this div
        div_end = content.find("</div>", search_pos)
        if div_end >= 0:
            div_end += 6  # len("</div>")
            old_div = content[search_pos:div_end]
            new_div = '<div className="flex gap-2 items-center">' + '\n'
            new_div += '              <button onClick={() => exportToCSV("orders")} className="px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-lg text-xs border border-cyan-500/30 hover:bg-cyan-500/30 flex items-center gap-1"><Download className="w-3 h-3" />导出订单</button>' + '\n'
            new_div += '              <button onClick={() => exportToCSV("finance")} className="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-lg text-xs border border-emerald-500/30 hover:bg-emerald-500/30 flex items-center gap-1"><DollarSign className="w-3 h-3" />导出财务</button>' + '\n'
            new_div += old_div
            content = content[:search_pos] + new_div + content[div_end:]
            print("3. Export buttons added")
        else:
            print("3. WARNING: div_end not found")
    else:
        print("3. WARNING: search_pos not found")

# 4. Add quick status change buttons in the detail modal for each status
# After the "手动派单" button, add more status buttons
manual_dispatch = '                <button onClick={() => {\n                    updateOrder(selectedOrder.id, { status: 1 });\n                    setStats(getStats());\n                    setSelectedOrder(null);\n                  }} className="w-full py-2 bg-pink-500 rounded-xl text-sm font-medium">手动派单</button>'

new_manual_dispatch = '''                <button onClick={() => {
                    updateOrder(selectedOrder.id, { status: 1 });
                    setStats(getStats());
                    setSelectedOrder(null);
                  }} className="w-full py-2 bg-pink-500 rounded-xl text-sm font-medium">手动派单</button>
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
              )}'''

content = content.replace(manual_dispatch, new_manual_dispatch)
print("4. Quick status change buttons added")

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(content)

print("\nAdmin page fully updated!")
print("Total lines:", content.count('\n'))