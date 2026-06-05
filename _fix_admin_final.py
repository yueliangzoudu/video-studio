with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    c = f.read()

# Remove the incorrectly inserted export buttons from the dispute section
# They appear as:
#             <div className="flex gap-2 items-center">
#               <button onClick={() => exportToCSV("orders")}...
#               <button onClick={() => exportToCSV("finance")}...
#             <div className="flex gap-2">

bad_section = """    <div className="flex gap-2 items-center">
              <button onClick={() => exportToCSV("orders")} className="px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-lg text-xs border border-cyan-500/30 hover:bg-cyan-500/30 flex items-center gap-1"><Download className="w-3 h-3" />导出订单</button>
              <button onClick={() => exportToCSV("finance")} className="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-lg text-xs border border-emerald-500/30 hover:bg-emerald-500/30 flex items-center gap-1"><DollarSign className="w-3 h-3" />导出财务</button>
            <div className="flex gap-2">"""

good_section = """            <div className="flex gap-2">"""

if bad_section in c:
    c = c.replace(bad_section, good_section)
    print("Removed incorrectly placed export buttons from dispute section!")
else:
    print("WARNING: could not find bad section")

# Now add export buttons to the correct location - the orders tab header
# Find the orders tab section
orders_tab = """          <div className="bg-white/5 rounded-2xl p-4 border border-white/10">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">订单管理</h2>
            </div>
            <div className="flex gap-2">"""

new_orders_tab = """          <div className="bg-white/5 rounded-2xl p-4 border border-white/10">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">订单管理</h2>
            </div>
            <div className="flex gap-2 items-center mb-3">
              <button onClick={() => exportToCSV("orders")} className="px-3 py-1 bg-cyan-500/20 text-cyan-300 rounded-lg text-xs border border-cyan-500/30 hover:bg-cyan-500/30 flex items-center gap-1"><Download className="w-3 h-3" />导出订单</button>
              <button onClick={() => exportToCSV("finance")} className="px-3 py-1 bg-emerald-500/20 text-emerald-300 rounded-lg text-xs border border-emerald-500/30 hover:bg-emerald-500/30 flex items-center gap-1"><DollarSign className="w-3 h-3" />导出财务</button>
            </div>
            <div className="flex gap-2">"""

if orders_tab in c:
    c = c.replace(orders_tab, new_orders_tab)
    print("Added export buttons to orders tab!")
else:
    print("WARNING: could not find orders tab section")

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(c)

print("Admin page final fix done!")