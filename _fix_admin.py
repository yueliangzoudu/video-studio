import base64

with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    content = f.read()

# 1. Add CSV export function - find after the profit line
csv_export = '''
  // Export to CSV
  const exportToCSV = (type: string) => {
    const orders = stats.allOrders;
    if (type === "orders") {
      const headers = "订单号,客户,类型,页数,风格,价格,状态,创建时间,截止时间,需求\\n";
      const rows = orders.map(o =>
        o.id + "," + o.client + "," + o.vtype + "," + o.pages + "," + o.style + "," + o.price + "," + statuses[o.status] + "," + o.createdAt + "," + o.deadline + "," + (o.description || "").replace(/\\n/g, " ")
      ).join("\\n");
      const bom = "\\uFEFF";
      const blob = new Blob([bom + headers + rows], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "orders_" + new Date().toISOString().slice(0, 10) + ".csv";
      a.click();
      URL.revokeObjectURL(url);
    } else if (type === "finance") {
      const incomeOrders = orders.filter((o: any) => o.status === 3);
      const totalIncome = incomeOrders.reduce((s: number, o: any) => s + (o.price || 0), 0);
      const totalCost = editors.filter((e: any) => e.active).reduce((s: number, e: any) => s + (e.monthIncome || 0) * 0.4, 0);
      const headers = "项目,金额\\n";
      const rows = "总收入," + totalIncome + "\\n总成本," + totalCost + "\\n利润," + (totalIncome - totalCost);
      const blob = new Blob([headers + rows], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = "finance_" + new Date().toISOString().slice(0, 10) + ".csv";
      a.click();
      URL.revokeObjectURL(url);
    }
  };
'''

# Find the profit line and insert CSV export after it
profit_line = "  const profit = stats.totalIncome - editors.filter(e => e.active).reduce((s, e) => s + e.monthIncome * 0.4, 0);"
if profit_line in content:
    content = content.replace(profit_line, profit_line + csv_export)
    print("CSV export added: OK")
else:
    print("WARNING: profit line not found")

# 2. Add status dropdown in the order table row
# Find the status cell in the table and add a quick change dropdown
old_status_cell = "{statuses[o.status]}"
new_status_cell = '''<select value={o.status} onChange={e => {
                  updateOrder(o.id, { status: parseInt(e.target.value) });
                  setStats(getStats());
                }} className="text-xs px-1 py-0.5 rounded bg-white/10 border border-white/10 outline-none cursor-pointer"
                onClick={e => e.stopPropagation()}>''' + '\n' + '''                  {statuses.map((s, i) => <option key={i} value={i}>{s}</option>)}''' + '\n' + '''              </select>'''

if old_status_cell in content:
    content = content.replace(old_status_cell, new_status_cell)
    print("Status dropdown added: OK")
else:
    print("WARNING: status cell not found")

# 3. Add export button to the admin page
# Find the tab buttons and add export button
old_finance_header = '              <div className="flex items-center justify-between">'
# Only replace the first occurrence (finance header)
parts = old_finance_header.split(old_finance_header)
if len(parts) > 1:
    # Find the finance tab section
    finance_idx = content.find("finance")
    if finance_idx >= 0:
        # Find the finance tab's header
        finance_content = content[finance_idx:]
        header_pos = finance_content.find("flex items-center justify-between")
        if header_pos >= 0:
            section_start = finance_idx + header_pos
            section_end = section_start + len("flex items-center justify-between")
            # Actually let's do this differently - find the div after finance tab content
            pass

# Simpler approach: add export buttons to the orders section
old_orders_header = "          <div className="bg-white/5 rounded-2xl p-4 border border-white/10 mb-4">"
if old_orders_header in content:
    # Find the first occurrence (this is likely the orders section)
    first_pos = content.find(old_orders_header)
    # Find the search + filter row after this
    search_row = '            <div className="flex gap-2">'
    search_pos = content.find(search_row, first_pos)
    if search_pos > 0:
        # Insert export button before the search div
        old_search_div = content[search_pos:search_pos + 200]
        # Find the closing of the search row
        close_pos = old_search_div.find("</div>")
        if close_pos > 0:
            new_search_row = '''            <div className="flex gap-2 items-center">''' + '\n' + '''              <button onClick={() => exportToCSV("orders")} className="px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-lg text-xs border border-cyan-500/30 hover:bg-cyan-500/30 flex items-center gap-1"><Download className="w-3 h-3" />导出订单</button>''' + '\n''' + '''              <button onClick={() => exportToCSV("finance")} className="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-lg text-xs border border-emerald-500/30 hover:bg-emerald-500/30 flex items-center gap-1"><DollarSign className="w-3 h-3" />导出财务</button>''' + '\n' + old_search_div[close_pos:]
            content = content[:search_pos] + new_search_row + content[search_pos + close_pos + 6:]
            print("Export buttons added: OK")
        else:
            print("WARNING: could not find search row end")
    else:
        print("WARNING: could not find search row")

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(content)

print("Admin page updated!")
print("File lines:", content.count('\n'))