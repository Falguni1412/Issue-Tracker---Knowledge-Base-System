/* ==========================================================================
   Charts Module — ApexCharts Wrapper for SaaS Dashboard & Productivity
   ========================================================================== */

const Charts = {
  renderResolutionTrend(containerId, trendData) {
    const el = document.getElementById(containerId);
    if (!el || !window.ApexCharts) return;

    el.innerHTML = '';

    const categories = trendData.map(t => t.day);
    const seriesData = trendData.map(t => t.count);

    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';

    const options = {
      chart: {
        type: 'area',
        height: 280,
        toolbar: { show: false },
        background: 'transparent',
      },
      colors: ['#6366f1'],
      stroke: { curve: 'smooth', width: 3 },
      fill: {
        type: 'gradient',
        gradient: {
          shadeIntensity: 1,
          opacityFrom: 0.45,
          opacityTo: 0.05,
          stops: [0, 90, 100]
        }
      },
      series: [{ name: 'Issues Resolved', data: seriesData }],
      xaxis: {
        categories: categories,
        labels: { style: { colors: isDark ? '#94a3b8' : '#64748b' } }
      },
      yaxis: {
        labels: { style: { colors: isDark ? '#94a3b8' : '#64748b' } }
      },
      grid: { borderColor: isDark ? '#1e293b' : '#e2e8f0' },
      theme: { mode: isDark ? 'dark' : 'light' }
    };

    const chart = new ApexCharts(el, options);
    chart.render();
  },

  renderDonutChart(containerId, labels, seriesData, colors) {
    const el = document.getElementById(containerId);
    if (!el || !window.ApexCharts) return;

    el.innerHTML = '';
    const isDark = document.documentElement.getAttribute('data-theme') === 'dark';

    const options = {
      chart: { type: 'donut', height: 280, background: 'transparent' },
      labels: labels,
      series: seriesData,
      colors: colors || ['#3b82f6', '#8b5cf6', '#f59e0b', '#10b981', '#64748b'],
      legend: { position: 'bottom', labels: { colors: isDark ? '#f8fafc' : '#0f172a' } },
      theme: { mode: isDark ? 'dark' : 'light' }
    };

    const chart = new ApexCharts(el, options);
    chart.render();
  }
};
