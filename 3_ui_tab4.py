# BUILD: v3.1-empty-test-sandbox | DATE: 2026-12-05 23:45
# ENCODING: UTF-8 (no BOM)
# CODE: (ui_tab4_3_v31_clean_empty_sandbox_for_future_experiments_u8) — Clears Steam showcase from Тест tab, leaving a clean sandbox panel for upcoming experiments

HTML = (
# === BLOCK: html ===
r"""
<div id="v4" style="display:none">
  <div id="test_box4" class="panel" style="color:#9aa5b4">
    Вкладка «Тест» очищена и готова для новых экспериментов.
  </div>
</div>
"""
# === END BLOCK: html ===
)

JS = r"""
// === BLOCK: main ===
// Площадка для новых экспериментов на вкладке «Тест»
// === END BLOCK: main ===
"""
