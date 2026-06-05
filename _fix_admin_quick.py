with open("src/app/admin/page.tsx", "r", encoding="utf-8-sig") as f:
    c = f.read()

# Replace the quick actions section
old = """              {selectedOrder.status === 0 && (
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

new = """              {selectedOrder.status === 0 && (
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

if old in c:
    c = c.replace(old, new)
    print("Quick action buttons fixed!")
else:
    # The text might have different indentation or the status === 0 part was already changed
    print("WARNING: could not find exact match, trying line-by-line...")
    lines = c.split('\n')
    out = []
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        # Find the end of quick actions section
        if '手动派单' in line and 'bg-pink-500' in line:
            # Skip to the closing )}
            i += 1
            while i < len(lines):
                out.append(lines[i])
                if ')}' in lines[i] and 'status === 0' not in lines[i]:
                    break
                i += 1
            # Now add the new buttons
            out.append('              )}')
            out.append('              {selectedOrder.status === 1 && (')
            out.append('                <button onClick={() => {')
            out.append('                  updateOrder(selectedOrder.id, { status: 2 });')
            out.append('                  setStats(getStats());')
            out.append('                  setSelectedOrder(null);')
            out.append('                }} className="w-full py-2 bg-purple-500 rounded-xl text-sm font-medium mb-2">提交审核</button>')
            out.append('              )}')
            out.append('              {selectedOrder.status === 2 && (')
            out.append('                <button onClick={() => {')
            out.append('                  updateOrder(selectedOrder.id, { status: 3 });')
            out.append('                  setStats(getStats());')
            out.append('                  setSelectedOrder(null);')
            out.append('                }} className="w-full py-2 bg-green-500 rounded-xl text-sm font-medium mb-2">标记交付</button>')
            out.append('              )}')
        i += 1
    c = '\n'.join(out)
    print("Fixed via line-by-line!")

with open("src/app/admin/page.tsx", "w", encoding="utf-8-sig") as f:
    f.write(c)

print("Admin page updated!")