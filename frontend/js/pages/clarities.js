/* 宝石切磨鉴证台 · clarities（FC-PAD-03：鉴级齐套灯，未齐禁开净度） */
(function () {
  GF.bindPage({
    active: 'clarities',
    apiBase: '/api/clarities',
    preferredKeys: ['id', 'clarity_no', 'stone_no', 'grade', 'rank', 'status', 'note'],
    formMap: {
      grade: (v) => Number(v),
    },
    onAfterLoad(data) {
      renderLamps((data.page && data.page.gates) || []);
    },
  });

  function renderLamps(gates) {
    const host = document.getElementById('gate-lamps');
    if (!host) return;
    if (!gates.length) {
      host.innerHTML = "<p class='muted'>暂无齐套灯数据</p>";
      return;
    }
    host.innerHTML = gates.map((g) => {
      const reasons = (g.reasons || []).length
        ? `<span class="gate-reasons">${g.reasons.map((r) => GF.esc(r)).join('；')}</span>`
        : '<span class="gate-reasons muted">齐套可鉴</span>';
      const bucketText = { unaligned: '未齐', ready: '齐套待鉴', graded: '已鉴' }[g.bucket] || g.bucket;
      return `
        <div class="gate-row lamp-${GF.esc(g.lamp)}">
          <span class="lamp-dot"></span>
          <strong>${GF.esc(g.stone_no)}</strong>
          <span class="gate-bucket">${GF.esc(bucketText)}</span>
          <span class="gate-face">面数 ${GF.esc(g.face_count)} · ${GF.esc(g.facet_status || '无精琢')}</span>
          ${reasons}
        </div>`;
    }).join('');
  }
})();
