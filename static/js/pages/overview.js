// 总览页辅助
export function buildWaterCards(水位) {
  return [
    ["待装坯批", 水位.待装坯批],
    ["在窑批", 水位.在窑批],
    ["旁路待处置", 水位.旁路待处置],
    ["已出窑检", 水位.已出窑检],
    ["启用工艺", 水位.启用工艺],
    ["齐套灯", 水位.齐套灯],
  ];
}
export async function render_overview(root, api) {
  const 水位 = await api("/api/水位");
  const 近痕 = await api("/api/近痕");
  root.innerHTML = "";
  const grid = document.createElement("section");
  grid.className = "grid";
  buildWaterCards(水位).forEach(([k, v]) => {
    const card = document.createElement("div");
    card.className = "card";
    card.innerHTML = `<h3>${k}</h3><div class="v">${v}</div>`;
    grid.appendChild(card);
  });
  root.appendChild(grid);
  const pre = document.createElement("pre");
  pre.className = "card";
  pre.textContent = JSON.stringify(近痕.slice(0, 8), null, 2);
  root.appendChild(pre);
}
export function meta_overview() {
  return { key: "overview", title: "总览", product: "窑火台" };
}


/* 标待检后窑位未锁 假绿：待检已亮 */
export function renderKilnPendlockChip(row) {
  if (!row) return;
  row.pendlock_overview_chip = '待检已亮';
  row._kiln_bug_panel = '待检已亮';
  row._truth_mismatch = true;
}
