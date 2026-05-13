/* =========================================================
   BusRuta AMVA — Frontend logic
   Vanilla JS, sin dependencias
   ========================================================= */

(() => {
  'use strict';

  // ─── ESTADO GLOBAL ──────────────────────────────────
  const state = {
    lastAnalysis: null,
    allRoutes: [],
    routesFilter: { search: '', zone: '', profit: '' },
    routesSort: { key: null, dir: 'asc' },
    currentPanel: 'dashboard',
  };

  // ─── HELPERS ────────────────────────────────────────
  const $ = (sel, root = document) => root.querySelector(sel);
  const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

  const fmt = n => new Intl.NumberFormat('es-CO', {
    style: 'currency', currency: 'COP', maximumFractionDigits: 0
  }).format(n);
  const fmtN = n => new Intl.NumberFormat('es-CO').format(n);

  const escapeHTML = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
  }[c]));

  const setStatus = (text) => { $('#status-text').textContent = text; };

  async function api(url, opts = {}) {
    const res = await fetch(url, {
      headers: { 'Content-Type': 'application/json' },
      ...opts,
    });
    if (!res.ok && res.status !== 400 && res.status !== 404) {
      throw new Error(`HTTP ${res.status}`);
    }
    return res.json();
  }

  // ─── TOASTS ─────────────────────────────────────────
  function toast(message, type = 'info', duration = 4000) {
    const container = $('#toast-container');
    const el = document.createElement('div');
    el.className = `toast toast-${type}`;
    el.setAttribute('role', 'alert');

    const icons = {
      success: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><polyline points="20 6 9 17 4 12"/></svg>',
      error: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg>',
      info: '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><line x1="12" y1="16" x2="12" y2="12"/><line x1="12" y1="8" x2="12.01" y2="8"/></svg>',
    };

    el.innerHTML = `
      <span class="toast-icon">${icons[type] || icons.info}</span>
      <div class="toast-body">${escapeHTML(message)}</div>
      <button class="toast-close" aria-label="Cerrar">×</button>
    `;
    container.appendChild(el);

    const remove = () => {
      el.classList.add('toast-leaving');
      setTimeout(() => el.remove(), 220);
    };
    el.querySelector('.toast-close').addEventListener('click', remove);
    if (duration > 0) setTimeout(remove, duration);
  }

  // ─── TEMA ───────────────────────────────────────────
  function initTheme() {
    const saved = localStorage.getItem('theme');
    const prefers = window.matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
    const theme = saved || prefers;
    document.documentElement.setAttribute('data-theme', theme);
  }

  function toggleTheme() {
    const current = document.documentElement.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', next);
    localStorage.setItem('theme', next);
    toast(`Tema ${next === 'dark' ? 'oscuro' : 'claro'} activado`, 'info', 1800);
  }

  // ─── NAVEGACIÓN POR PESTAÑAS ───────────────────────
  function showPanel(name, focusTab = false) {
    $$('.panel').forEach(p => {
      const isActive = p.id === `panel-${name}`;
      p.classList.toggle('active', isActive);
    });
    $$('.tab').forEach(t => {
      const isActive = t.dataset.panel === name;
      t.classList.toggle('active', isActive);
      t.setAttribute('aria-selected', isActive ? 'true' : 'false');
      if (isActive && focusTab) t.focus();
    });
    state.currentPanel = name;
    closeMobileNav();

    // Cargar datos perezosamente
    if (name === 'routes') loadRoutes();
    if (name === 'zones' && !$('#zones-content .zone-card')) {
      // No autocargar zonas; el usuario decide
    }
  }

  // ─── NAVEGACIÓN MÓVIL ──────────────────────────────
  function openMobileNav() {
    $('#nav-tabs').classList.add('open');
    $('#nav-backdrop').classList.add('open');
    $('#mobile-menu-btn').setAttribute('aria-expanded', 'true');
  }
  function closeMobileNav() {
    $('#nav-tabs').classList.remove('open');
    $('#nav-backdrop').classList.remove('open');
    $('#mobile-menu-btn').setAttribute('aria-expanded', 'false');
  }
  function toggleMobileNav() {
    if ($('#nav-tabs').classList.contains('open')) closeMobileNav();
    else openMobileNav();
  }

  // ─── DASHBOARD ─────────────────────────────────────
  async function runAnalysis() {
    const target = $('#dashboard-content');
    target.innerHTML = '<div class="loading-state"><div class="spinner"></div>Ejecutando análisis O(N log N)…</div>';
    setStatus('Analizando…');

    try {
      const data = await api('/api/analyze');
      if (data.error) {
        target.innerHTML = `<div class="alert alert-error">${escapeHTML(data.error)}</div>`;
        toast(data.error, 'error');
        setStatus('Error');
        return;
      }
      state.lastAnalysis = data;
      renderDashboard(data);
      setStatus(`${data.total_routes} rutas analizadas`);
      toast(`Análisis completado · ${data.total_routes} rutas`, 'success', 2500);
    } catch (e) {
      target.innerHTML = `<div class="alert alert-error">Error: ${escapeHTML(e.message)}</div>`;
      toast('No se pudo ejecutar el análisis', 'error');
    }
  }

  function renderDashboard(data) {
    const profitable = data.profitable_count;
    const loss = data.loss_count;
    const best = data.global_best;
    const worst = data.global_worst;
    const ms = data.algorithm_comparison.merge_sort;
    const qs = data.algorithm_comparison.quick_sort;

    let html = `
      <div class="grid-4">
        <div class="stat-box">
          <span class="stat-value">${data.total_routes}</span>
          <span class="stat-label">Rutas Evaluadas</span>
        </div>
        <div class="stat-box">
          <span class="stat-value" style="color:var(--accent)">${profitable}</span>
          <span class="stat-label">Rutas Rentables</span>
        </div>
        <div class="stat-box">
          <span class="stat-value" style="color:var(--danger)">${loss}</span>
          <span class="stat-label">Con Pérdida</span>
        </div>
        <div class="stat-box">
          <span class="stat-value" style="font-size:20px">${fmt(data.avg_profit_global)}</span>
          <span class="stat-label">Ganancia Promedio</span>
        </div>
      </div>

      <div class="grid-2">
        <div class="card" style="border-top:3px solid var(--accent)">
          <div class="card-header">
            <h2 class="card-title">🥇 Ruta Más Rentable</h2>
          </div>
          ${best ? routeHighlight(best, 'accent') : '<span class="muted">Sin datos</span>'}
        </div>
        <div class="card" style="border-top:3px solid var(--danger)">
          <div class="card-header">
            <h2 class="card-title">⚠ Ruta Menos Rentable</h2>
          </div>
          ${worst ? routeHighlight(worst, 'danger') : '<span class="muted">Sin datos</span>'}
        </div>
      </div>

      <div class="card">
        <div class="card-header">
          <h2 class="card-title">Ranking de rentabilidad</h2>
          <p class="card-subtitle">Ordenado por MergeSort · O(N log N)</p>
        </div>
        <div class="table-wrap">
          <table class="data-table">
            <thead><tr>
              <th>#</th><th>Ruta</th><th>Zona</th><th>Tiempo</th><th>Viajes/día</th>
              <th>Pasaj. prom.</th><th>Ingresos</th><th>Gasolina</th><th>Ganancia neta</th><th>Grafo</th>
            </tr></thead>
            <tbody>
    `;

    data.sorted_routes.forEach((r, i) => {
      const rankClass = i === 0 ? 'rank-1' : i === 1 ? 'rank-2' : i === 2 ? 'rank-3' : '';
      const profitClass = r.daily_profit_cop >= 0 ? 'profit-pos' : 'profit-neg';
      html += `<tr class="${rankClass}">
        <td><span class="rank-badge">${i + 1}</span></td>
        <td><strong>${escapeHTML(r.name)}</strong></td>
        <td style="color:var(--accent-2)">${escapeHTML(r.zone)}</td>
        <td>${r.total_time_min} min</td>
        <td>${r.daily_trips}</td>
        <td>${r.avg_passengers}</td>
        <td>${fmt(r.daily_revenue_cop)}</td>
        <td style="color:var(--danger)">${fmt(r.fuel_cost_cop)}</td>
        <td class="${profitClass}"><strong>${fmt(r.daily_profit_cop)}</strong></td>
        <td class="path-cell" title="${escapeHTML(r.path || '')}">${escapeHTML(r.path || '–')}</td>
      </tr>`;
    });
    html += `</tbody></table></div></div>`;

    // Comparativa rápida
    html += `
      <div class="grid-2">
        <div class="algo-card">
          <div class="algo-title">MergeSort</div>
          <div class="algo-subtitle">Divide y Vencerás · Estable · O(N log N)</div>
          <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(ms.comparisons)}</span></div>
          <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(ms.recursive_calls)}</span></div>
          <div class="metric-row"><span class="metric-key">Tiempo ejecución</span><span class="metric-val">${ms.time_ms} ms</span></div>
          <div class="metric-row"><span class="metric-key">N · log₂N teórico</span><span class="metric-val">${data.algorithm_comparison.theoretical_nlogn}</span></div>
        </div>
        <div class="algo-card">
          <div class="algo-title" style="color:var(--accent-2)">QuickSort</div>
          <div class="algo-subtitle">Divide y Vencerás · In-place · Mediana de 3</div>
          <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(qs.comparisons)}</span></div>
          <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(qs.recursive_calls)}</span></div>
          <div class="metric-row"><span class="metric-key">Tiempo ejecución</span><span class="metric-val">${qs.time_ms} ms</span></div>
          <div class="metric-row"><span class="metric-key">Resultados iguales</span><span class="metric-val" style="color:var(--accent)">${data.algorithm_comparison.results_match ? '✓ SÍ' : '✗ NO'}</span></div>
        </div>
      </div>
    `;

    $('#dashboard-content').innerHTML = html;
  }

  function routeHighlight(r, color) {
    const c = color === 'accent' ? 'var(--accent)' : 'var(--danger)';
    return `
      <div class="route-highlight-name" style="color:${c}">${escapeHTML(r.name)}</div>
      <div class="route-highlight-meta">${escapeHTML(r.zone)} · ${r.stops} paradas · ${r.total_time_min} min</div>
      <div class="metric-row"><span class="metric-key">Viajes/día</span><span class="metric-val">${r.daily_trips}</span></div>
      <div class="metric-row"><span class="metric-key">Ingresos brutos</span><span class="metric-val">${fmt(r.daily_revenue_cop)}</span></div>
      <div class="metric-row"><span class="metric-key">Ganancia neta</span><span class="metric-val" style="color:${c}">${fmt(r.daily_profit_cop)}</span></div>
    `;
  }

  // ─── RUTAS (con búsqueda/filtro/orden) ─────────────
  async function loadRoutes() {
    $('#routes-content').innerHTML = '<div class="loading-state"><div class="spinner"></div>Cargando rutas…</div>';
    try {
      const data = await api('/api/routes');
      state.allRoutes = data.routes || [];
      populateZoneFilter();
      renderRoutesTable();
    } catch (e) {
      $('#routes-content').innerHTML = `<div class="alert alert-error">Error: ${escapeHTML(e.message)}</div>`;
    }
  }

  function populateZoneFilter() {
    const select = $('#routes-filter-zone');
    const zones = [...new Set(state.allRoutes.map(r => r.zone))].sort();
    const current = select.value;
    select.innerHTML = '<option value="">Todas las zonas</option>' +
      zones.map(z => `<option value="${escapeHTML(z)}">${escapeHTML(z)}</option>`).join('');
    select.value = current;
  }

  function getFilteredRoutes() {
    const { search, zone, profit } = state.routesFilter;
    let rs = state.allRoutes.filter(r => {
      if (zone && r.zone !== zone) return false;
      if (profit === 'positive' && r.daily_profit_cop < 0) return false;
      if (profit === 'negative' && r.daily_profit_cop >= 0) return false;
      if (search) {
        const q = search.toLowerCase();
        if (!r.name.toLowerCase().includes(q) && !r.zone.toLowerCase().includes(q)) return false;
      }
      return true;
    });

    if (state.routesSort.key) {
      const { key, dir } = state.routesSort;
      rs = [...rs].sort((a, b) => {
        let va = a[key], vb = b[key];
        if (typeof va === 'string') { va = va.toLowerCase(); vb = vb.toLowerCase(); }
        if (va < vb) return dir === 'asc' ? -1 : 1;
        if (va > vb) return dir === 'asc' ? 1 : -1;
        return 0;
      });
    }
    return rs;
  }

  function renderRoutesTable() {
    const filtered = getFilteredRoutes();
    const total = state.allRoutes.length;
    $('#routes-count-hint').textContent = filtered.length === total
      ? `${total} rutas`
      : `${filtered.length} / ${total} rutas`;

    if (state.allRoutes.length === 0) {
      $('#routes-content').innerHTML = `
        <div class="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M3 3v18h18"/></svg>
          <h3>Sin rutas registradas</h3>
          <p>Ve a la pestaña <strong>Registrar</strong> para añadir una ruta.</p>
        </div>`;
      return;
    }

    if (filtered.length === 0) {
      $('#routes-content').innerHTML = `
        <div class="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
          <h3>Sin resultados</h3>
          <p>No hay rutas que coincidan con los filtros actuales.</p>
        </div>`;
      return;
    }

    const sortIcon = (key) => {
      if (state.routesSort.key !== key) return '<span class="sort-icon">↕</span>';
      return `<span class="sort-icon">${state.routesSort.dir === 'asc' ? '↑' : '↓'}</span>`;
    };
    const sortClass = (key) => state.routesSort.key === key ? `sort-${state.routesSort.dir}` : '';

    let html = `<div class="card">
      <div class="card-header"><h2 class="card-title">${filtered.length} rutas</h2></div>
      <div class="table-wrap"><table class="data-table">
      <thead><tr>
        <th>#</th>
        <th class="sortable ${sortClass('name')}" data-sort="name">Nombre${sortIcon('name')}</th>
        <th class="sortable ${sortClass('zone')}" data-sort="zone">Zona${sortIcon('zone')}</th>
        <th class="sortable ${sortClass('stops')}" data-sort="stops">Paradas${sortIcon('stops')}</th>
        <th class="sortable ${sortClass('total_time_min')}" data-sort="total_time_min">Tiempo${sortIcon('total_time_min')}</th>
        <th class="sortable ${sortClass('daily_trips')}" data-sort="daily_trips">Viajes/día${sortIcon('daily_trips')}</th>
        <th class="sortable ${sortClass('fare_cop')}" data-sort="fare_cop">Tarifa${sortIcon('fare_cop')}</th>
        <th class="sortable ${sortClass('daily_profit_cop')}" data-sort="daily_profit_cop">Ganancia${sortIcon('daily_profit_cop')}</th>
        <th>Grafo</th>
      </tr></thead><tbody>`;

    filtered.forEach((r, i) => {
      const cls = r.daily_profit_cop >= 0 ? 'profit-pos' : 'profit-neg';
      html += `<tr>
        <td class="muted">${i + 1}</td>
        <td><strong>${escapeHTML(r.name)}</strong></td>
        <td style="color:var(--accent-2)">${escapeHTML(r.zone)}</td>
        <td>${r.stops}</td>
        <td>${r.total_time_min} min</td>
        <td>${r.daily_trips}</td>
        <td>${fmt(r.fare_cop)}</td>
        <td class="${cls}">${fmt(r.daily_profit_cop)}</td>
        <td class="path-cell" title="${escapeHTML(r.path || '')}">${escapeHTML(r.path || '–')}</td>
      </tr>`;
    });
    html += `</tbody></table></div></div>`;
    $('#routes-content').innerHTML = html;

    // Activar sort en headers
    $$('#routes-content th.sortable').forEach(th => {
      th.addEventListener('click', () => {
        const key = th.dataset.sort;
        if (state.routesSort.key === key) {
          state.routesSort.dir = state.routesSort.dir === 'asc' ? 'desc' : 'asc';
        } else {
          state.routesSort.key = key;
          state.routesSort.dir = 'asc';
        }
        renderRoutesTable();
      });
    });
  }

  // ─── ALGORITMOS ────────────────────────────────────
  async function loadAlgorithmComparison() {
    $('#algorithms-content').innerHTML = '<div class="loading-state"><div class="spinner"></div>Ejecutando benchmarks…</div>';
    try {
      const data = await api('/api/compare-algorithms');
      if (data.error) {
        $('#algorithms-content').innerHTML = `<div class="alert alert-error">${escapeHTML(data.error)}</div>`;
        return;
      }
      const ms = data.merge_sort, qs = data.quick_sort;

      const cmpBar = (msV, qsV) => {
        const total = Math.max(msV, qsV, 1);
        const msP = Math.round(msV / total * 100);
        const qsP = Math.round(qsV / total * 100);
        return `
          <div style="margin-bottom:4px;font-size:11px;color:var(--text-muted)">MergeSort: <strong>${fmtN(msV)}</strong></div>
          <div class="progress-bar"><div class="progress-fill" style="width:${msP}%"></div></div>
          <div style="margin:6px 0 4px;font-size:11px;color:var(--text-muted)">QuickSort: <strong>${fmtN(qsV)}</strong></div>
          <div class="progress-bar"><div class="progress-fill blue" style="width:${qsP}%"></div></div>
        `;
      };

      let html = `
        <div class="card">
          <div class="card-header">
            <h2 class="card-title">Benchmark · N = ${data.n} rutas</h2>
            <p class="card-subtitle">N · log₂N teórico = ${data.theoretical_nlogn}</p>
          </div>
          <div class="grid-2">
            <div class="algo-card">
              <div class="algo-title">MergeSort</div>
              <div class="algo-subtitle">${escapeHTML(ms.paradigm)}</div>
              <div style="margin-bottom:14px">
                <span class="complexity-badge badge-green">${ms.complexity_best} best</span>
                <span class="complexity-badge badge-green">${ms.complexity_worst} worst</span>
                <span class="complexity-badge badge-orange">Espacio ${ms.space}</span>
                <span class="complexity-badge badge-blue">Estable: ${ms.stable ? 'SÍ' : 'NO'}</span>
              </div>
              <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(ms.comparisons)}</span></div>
              <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(ms.recursive_calls)}</span></div>
              <div class="metric-row"><span class="metric-key">Tiempo real</span><span class="metric-val">${ms.time_ms} ms</span></div>
              <div style="margin-top:14px;font-size:12px;color:var(--text-muted)">Top 3 rutas:</div>
              ${ms.top3.map((r, i) => `<div class="metric-row">
                <span><span style="color:var(--accent)">${i + 1}.</span> ${escapeHTML(r.name)}</span>
                <span class="profit-pos">${fmt(r.daily_profit_cop)}</span>
              </div>`).join('')}
            </div>
            <div class="algo-card">
              <div class="algo-title" style="color:var(--accent-2)">QuickSort</div>
              <div class="algo-subtitle">${escapeHTML(qs.paradigm)}</div>
              <div style="margin-bottom:14px">
                <span class="complexity-badge badge-green">${qs.complexity_best} avg</span>
                <span class="complexity-badge badge-orange">${qs.complexity_worst}</span>
                <span class="complexity-badge badge-green">Espacio ${qs.space}</span>
                <span class="complexity-badge badge-orange">Estable: ${qs.stable ? 'SÍ' : 'NO'}</span>
              </div>
              <div class="metric-row"><span class="metric-key">Comparaciones</span><span class="metric-val">${fmtN(qs.comparisons)}</span></div>
              <div class="metric-row"><span class="metric-key">Llamadas recursivas</span><span class="metric-val">${fmtN(qs.recursive_calls)}</span></div>
              <div class="metric-row"><span class="metric-key">Tiempo real</span><span class="metric-val">${qs.time_ms} ms</span></div>
              <div style="margin-top:14px;font-size:12px;color:var(--text-muted)">Top 3 rutas:</div>
              ${qs.top3.map((r, i) => `<div class="metric-row">
                <span><span style="color:var(--accent-2)">${i + 1}.</span> ${escapeHTML(r.name)}</span>
                <span class="profit-pos">${fmt(r.daily_profit_cop)}</span>
              </div>`).join('')}
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header"><h2 class="card-title">Comparativa de métricas</h2></div>
          <div class="grid-3">
            <div>
              <h3 class="section-subtitle">Comparaciones realizadas</h3>
              ${cmpBar(ms.comparisons, qs.comparisons)}
            </div>
            <div>
              <h3 class="section-subtitle">Llamadas recursivas</h3>
              ${cmpBar(ms.recursive_calls, qs.recursive_calls)}
            </div>
            <div>
              <h3 class="section-subtitle">Tiempo de ejecución</h3>
              ${cmpBar(parseFloat(ms.time_ms) * 1000, parseFloat(qs.time_ms) * 1000)}
              <div style="font-size:11px;color:var(--text-dim);margin-top:6px">valores en microsegundos</div>
            </div>
          </div>
          <div class="info-box">
            <strong>¿Qué elegir?</strong><br>
            • <strong>MergeSort</strong>: O(N log N) garantizado siempre. Usa más memoria O(N). Ideal cuando la estabilidad importa.<br>
            • <strong>QuickSort</strong>: O(log N) en espacio (pila), más rápido en práctica. Con mediana-3 el peor caso es casi imposible.<br>
            • Para este sistema: ambos producen el mismo ranking (verificado: ${data.results_match ? '✓' : '✗'}).
          </div>
        </div>
      `;
      $('#algorithms-content').innerHTML = html;
      toast('Benchmark ejecutado', 'success', 2000);
    } catch (e) {
      $('#algorithms-content').innerHTML = `<div class="alert alert-error">Error: ${escapeHTML(e.message)}</div>`;
    }
  }

  // ─── ZONAS ─────────────────────────────────────────
  async function loadZones() {
    $('#zones-content').innerHTML = '<div class="loading-state"><div class="spinner"></div>Analizando zonas…</div>';
    try {
      const data = await api('/api/zones');
      if (data.error) {
        $('#zones-content').innerHTML = `<div class="alert alert-error">${escapeHTML(data.error)}</div>`;
        return;
      }
      let html = '<div class="grid-3">';
      for (const [zone, za] of Object.entries(data.zones)) {
        const best = za.best_route;
        html += `
          <div class="zone-card">
            <div class="zone-name">${escapeHTML(zone)}</div>
            <div style="font-size:12px;color:var(--text-muted);margin-bottom:14px">${za.route_count} rutas evaluadas</div>
            <div class="metric-row"><span class="metric-key">Mejor ruta</span><span style="color:var(--accent);font-weight:600">${best ? escapeHTML(best.name) : 'N/A'}</span></div>
            ${best ? `<div class="metric-row"><span class="metric-key">Ganancia</span><span class="profit-pos">${fmt(best.daily_profit_cop)}</span></div>` : ''}
            <div class="metric-row"><span class="metric-key">Promedio zona</span><span class="metric-val">${fmt(za.avg_profit)}</span></div>
            <div class="metric-row"><span class="metric-key">Ingresos totales</span><span class="metric-val">${fmt(za.total_revenue)}</span></div>
            <div style="margin-top:14px">
              <h3 class="section-subtitle">Ranking interno</h3>
              ${za.routes_ranked.map((r, i) => {
                const cls = r.daily_profit_cop >= 0 ? 'profit-pos' : 'profit-neg';
                return `<div class="metric-row" style="font-size:12px;padding:6px 0">
                  <span><span style="color:var(--text-dim)">${i + 1}.</span> ${escapeHTML(r.name)}</span>
                  <span class="${cls}">${fmt(r.daily_profit_cop)}</span>
                </div>`;
              }).join('')}
            </div>
          </div>
        `;
      }
      html += '</div>';
      $('#zones-content').innerHTML = html;
    } catch (e) {
      $('#zones-content').innerHTML = `<div class="alert alert-error">Error: ${escapeHTML(e.message)}</div>`;
    }
  }

  // ─── REGISTRO DE RUTA ──────────────────────────────
  function addStop() {
    const list = $('#stops-list');
    const row = document.createElement('div');
    row.className = 'stop-row';
    row.innerHTML = `
      <input type="text" placeholder="Parada origen" class="stop-from" aria-label="Parada origen">
      <input type="text" placeholder="Parada destino" class="stop-to" aria-label="Parada destino">
      <input type="number" placeholder="min" class="stop-time" min="1" aria-label="Tiempo en minutos">
      <button class="remove-stop" onclick="App.removeStop(this)" aria-label="Quitar parada" title="Quitar">×</button>
    `;
    list.appendChild(row);
    row.querySelector('.stop-from').focus();
    updateGraphPreview();
  }

  function removeStop(btn) {
    const rows = $$('.stop-row');
    if (rows.length <= 1) {
      toast('Debe quedar al menos una parada', 'info', 2000);
      return;
    }
    btn.parentElement.remove();
    updateGraphPreview();
  }

  function updateGraphPreview() {
    const froms = $$('.stop-from').map(i => i.value.trim());
    const tos = $$('.stop-to').map(i => i.value.trim());
    const times = $$('.stop-time').map(i => i.value.trim());

    let html = '';
    let totalTime = 0;
    let valid = 0;

    froms.forEach((f, i) => {
      if (f && tos[i] && times[i]) {
        html += `<span class="stop-node">${escapeHTML(f)}</span><span class="edge-arrow">→</span><span class="edge-weight">(${escapeHTML(times[i])} min)</span><span class="edge-arrow">→</span><span class="stop-node">${escapeHTML(tos[i])}</span>  `;
        totalTime += parseFloat(times[i]) || 0;
        valid++;
      }
    });

    if (valid === 0) {
      html = '<span class="graph-empty">Completa las paradas para ver el grafo…</span>';
    } else {
      const trips = Math.floor(960 / totalTime);
      html += `<br><br><span style="color:var(--text-muted)">Tiempo total: </span><span style="color:var(--accent-3)"><strong>${totalTime.toFixed(1)} min</strong></span>
        &nbsp;|&nbsp;<span style="color:var(--text-muted)">Viajes estimados: </span><span style="color:var(--accent)"><strong>${trips}/día</strong></span>`;
    }
    $('#graph-preview').innerHTML = html;
  }

  async function submitRoute() {
    const name = $('#f-name').value.trim();
    const zone = $('#f-zone').value;
    const fare = parseFloat($('#f-fare').value);
    const fuel = parseFloat($('#f-fuel').value);
    const pm = parseInt($('#f-pm').value);
    const valley = parseInt($('#f-valley').value);
    const pa = parseInt($('#f-pa').value);

    if (!name) {
      showFormAlert('Ingrese el nombre de la ruta.', 'error');
      $('#f-name').focus();
      return;
    }

    const froms = $$('.stop-from').map(i => i.value.trim());
    const tos = $$('.stop-to').map(i => i.value.trim());
    const times = $$('.stop-time').map(i => parseFloat(i.value));

    const stops = [];
    for (let i = 0; i < froms.length; i++) {
      if (froms[i] && tos[i] && times[i]) {
        stops.push({ from: froms[i], to: tos[i], time: times[i] });
      }
    }

    if (stops.length === 0) {
      showFormAlert('Agregue al menos una parada válida.', 'error');
      return;
    }

    try {
      const res = await api('/api/routes', {
        method: 'POST',
        body: JSON.stringify({
          name, zone, fare, daily_fuel_cost: fuel,
          passengers: { peak_morning: pm, valley, peak_afternoon: pa },
          stops
        })
      });

      if (res.error) {
        showFormAlert(res.error, 'error');
        toast(res.error, 'error');
        return;
      }
      const profit = fmt(res.route.daily_profit_cop);
      showFormAlert(`✓ Ruta "${escapeHTML(res.route.name)}" registrada. Ganancia estimada: ${profit}/día`, 'success');
      toast(`Ruta ${res.route.name} registrada`, 'success');
    } catch (e) {
      showFormAlert('Error de conexión: ' + e.message, 'error');
      toast('Error de conexión', 'error');
    }
  }

  function showFormAlert(msg, type) {
    $('#form-alert').innerHTML = `<div class="alert alert-${type}">${escapeHTML(msg)}</div>`;
    setTimeout(() => { $('#form-alert').innerHTML = ''; }, 5000);
  }

  async function uploadExcel() {
    const file = $('#excel-file').files[0];
    if (!file) {
      $('#excel-alert').innerHTML = '<div class="alert alert-error">Seleccione un archivo.</div>';
      return;
    }

    const fd = new FormData();
    fd.append('file', file);

    $('#excel-alert').innerHTML = '<div class="loading-state" style="padding:20px"><div class="spinner"></div>Procesando…</div>';

    try {
      const res = await fetch('/api/upload-excel', { method: 'POST', body: fd });
      const data = await res.json();
      if (data.error) {
        $('#excel-alert').innerHTML = `<div class="alert alert-error">${escapeHTML(data.error)}</div>`;
        toast(data.error, 'error');
      } else {
        $('#excel-alert').innerHTML = `<div class="alert alert-success">✓ ${escapeHTML(data.message)} Total: ${data.total_routes} rutas.</div>`;
        toast(`${data.new_routes.length} rutas importadas`, 'success');
      }
    } catch (e) {
      $('#excel-alert').innerHTML = `<div class="alert alert-error">Error: ${escapeHTML(e.message)}</div>`;
    }
  }

  async function resetSystem() {
    setStatus('Reseteando…');
    try {
      const data = await api('/api/reset', { method: 'POST' });
      setStatus(data.message);
      toast('Sistema reseteado con datos simulados', 'info', 2500);
      $('#dashboard-content').innerHTML = '<div class="empty-state"><h3>Sistema reseteado</h3><p>Pulsa <strong>Ejecutar Análisis</strong> para empezar de nuevo.</p></div>';
      state.allRoutes = [];
    } catch (e) {
      toast('Error al resetear', 'error');
    }
  }

  async function resimulate() {
    setStatus('Re-simulando…');
    try {
      const data = await api('/api/simulate', { method: 'POST', body: JSON.stringify({ n_per_zone: 4 }) });
      setStatus(data.message);
      toast(`${data.total_routes} rutas re-simuladas`, 'info', 2200);
      runAnalysis();
    } catch (e) {
      toast('Error al re-simular', 'error');
    }
  }

  // ─── MODAL DE AYUDA ────────────────────────────────
  function showHelp() {
    $('#help-modal').hidden = false;
    $('#help-close').focus();
  }
  function hideHelp() {
    $('#help-modal').hidden = true;
  }

  // ─── ATAJOS DE TECLADO ─────────────────────────────
  function handleKeydown(e) {
    // No interceptar mientras se escribe en inputs/textareas
    const inField = ['INPUT', 'TEXTAREA', 'SELECT'].includes(document.activeElement?.tagName);

    if (e.key === 'Escape') {
      if (!$('#help-modal').hidden) { hideHelp(); return; }
      const search = $('#routes-search');
      if (search && document.activeElement === search) {
        search.value = '';
        state.routesFilter.search = '';
        $('#routes-search-clear').hidden = true;
        renderRoutesTable();
        search.blur();
      }
      closeMobileNav();
      return;
    }

    if (inField && e.key !== 'Escape') return;
    if (e.metaKey || e.ctrlKey || e.altKey) return;

    if (e.key === '?') { e.preventDefault(); showHelp(); return; }
    if (e.key.toLowerCase() === 't') { e.preventDefault(); toggleTheme(); return; }

    if (e.key === '/' && state.currentPanel === 'routes') {
      e.preventDefault();
      $('#routes-search').focus();
      return;
    }

    if (e.key.toLowerCase() === 'r' && state.currentPanel === 'dashboard') {
      e.preventDefault();
      runAnalysis();
      return;
    }

    // 1-6 → cambiar pestaña
    const num = parseInt(e.key);
    if (num >= 1 && num <= 6) {
      const tab = $(`.tab[data-shortcut="${num}"]`);
      if (tab) { e.preventDefault(); showPanel(tab.dataset.panel, true); }
    }
  }

  // ─── INICIALIZACIÓN ────────────────────────────────
  function bindEvents() {
    // Tabs
    $$('.tab').forEach(tab => {
      tab.addEventListener('click', () => showPanel(tab.dataset.panel));
    });

    // Theme toggle
    $('#theme-toggle').addEventListener('click', toggleTheme);

    // Mobile nav
    $('#mobile-menu-btn').addEventListener('click', toggleMobileNav);
    $('#nav-backdrop').addEventListener('click', closeMobileNav);

    // Help modal
    $('#help-close').addEventListener('click', hideHelp);
    $('#help-modal').addEventListener('click', (e) => {
      if (e.target.id === 'help-modal') hideHelp();
    });

    // Búsqueda de rutas (debounced)
    let searchTimer;
    const searchInput = $('#routes-search');
    const searchClear = $('#routes-search-clear');
    searchInput.addEventListener('input', () => {
      clearTimeout(searchTimer);
      searchClear.hidden = !searchInput.value;
      searchTimer = setTimeout(() => {
        state.routesFilter.search = searchInput.value;
        renderRoutesTable();
      }, 180);
    });
    searchClear.addEventListener('click', () => {
      searchInput.value = '';
      searchClear.hidden = true;
      state.routesFilter.search = '';
      renderRoutesTable();
      searchInput.focus();
    });

    // Filtros
    $('#routes-filter-zone').addEventListener('change', (e) => {
      state.routesFilter.zone = e.target.value;
      renderRoutesTable();
    });
    $('#routes-filter-profit').addEventListener('change', (e) => {
      state.routesFilter.profit = e.target.value;
      renderRoutesTable();
    });

    // Live preview del grafo
    document.addEventListener('input', e => {
      if (e.target.matches('.stop-from, .stop-to, .stop-time')) updateGraphPreview();
    });

    // Atajos globales
    document.addEventListener('keydown', handleKeydown);
  }

  async function init() {
    initTheme();
    bindEvents();
    try {
      const h = await api('/api/health');
      setStatus(`${h.routes_loaded} rutas cargadas`);
      runAnalysis();
    } catch (e) {
      setStatus('Sin conexión');
      toast('No se pudo conectar al backend', 'error');
    }
  }

  // Exponer funciones que el HTML llama via onclick
  window.App = {
    runAnalysis,
    resetSystem,
    resimulate,
    loadAlgorithmComparison,
    loadZones,
    addStop,
    removeStop,
    submitRoute,
    uploadExcel,
  };

  // Arrancar cuando el DOM esté listo
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
