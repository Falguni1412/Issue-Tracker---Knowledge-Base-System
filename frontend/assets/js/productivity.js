/* ==========================================================================
   Team Productivity Analytics Page JS
   ========================================================================== */

const ProductivityView = {
  async render(container) {
    container.innerHTML = `
      <div style="padding: 1.5rem; max-width: 1400px; margin: 0 auto;">
        
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.5rem;">
          <div>
            <h1 style="font-size: 1.6rem; font-weight: 800;">Team Productivity & Workload</h1>
            <p style="color: var(--text-muted); font-size: 0.9rem;">Analyze team resolution throughput, workload distribution, and overdue bottlenecks.</p>
          </div>
          <button class="btn btn-secondary btn-sm" id="btn-prod-refresh"><i class="bi bi-arrow-clockwise"></i> Refresh Analytics</button>
        </div>

        <!-- Productivity Grid -->
        <div class="productivity-grid" style="margin-bottom: 1.5rem;">
          <div class="card">
            <h3 style="font-size: 1.05rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-pie-chart" style="color: var(--primary-600);"></i> Issue Status Breakdown</h3>
            <div id="chart-status-donut" style="min-height: 280px;"></div>
          </div>

          <div class="card">
            <h3 style="font-size: 1.05rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-bar-chart" style="color: var(--color-pending);"></i> Priority Breakdown (Open Tickets)</h3>
            <div id="chart-priority-donut" style="min-height: 280px;"></div>
          </div>
        </div>

        <!-- Team Workload Distribution Table -->
        <div class="card">
          <h3 style="font-size: 1.1rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-people" style="color: var(--primary-600);"></i> Developer Workload & Performance</h3>
          <div style="overflow-x: auto;">
            <table style="width: 100%; border-collapse: collapse; text-align: left; font-size: 0.9rem;">
              <thead>
                <tr style="border-bottom: 2px solid var(--border-color); color: var(--text-muted);">
                  <th style="padding: 0.75rem;">Developer</th>
                  <th style="padding: 0.75rem;">Department</th>
                  <th style="padding: 0.75rem;">Open Issues</th>
                  <th style="padding: 0.75rem;">Resolved Issues</th>
                  <th style="padding: 0.75rem;">Critical Active</th>
                  <th style="padding: 0.75rem;">Overdue</th>
                </tr>
              </thead>
              <tbody id="team-workload-table-body">
                <tr><td colspan="6" style="padding: 1rem;"><div class="skeleton" style="height: 40px;"></div></td></tr>
              </tbody>
            </table>
          </div>
        </div>

      </div>
    `;

    document.getElementById('btn-prod-refresh')?.addEventListener('click', () => this.loadData());
    await this.loadData();
  },

  async loadData() {
    try {
      const [workloadRes, trendsRes] = await Promise.all([
        API.get('/dashboard/team-workload/'),
        API.get('/dashboard/trends/')
      ]);

      // Render Workload Table
      const tbody = document.getElementById('team-workload-table-body');
      if (tbody && workloadRes.success) {
        tbody.innerHTML = workloadRes.data.map(item => `
          <tr style="border-bottom: 1px solid var(--border-color);">
            <td style="padding: 0.75rem; font-weight: 600; display: flex; align-items: center; gap: 0.5rem;">
              <img src="${item.user.avatar_url}" style="width: 28px; height: 28px; border-radius: 50%;">
              ${item.user.full_name}
            </td>
            <td style="padding: 0.75rem; color: var(--text-muted);">${item.user.department || 'Engineering'}</td>
            <td style="padding: 0.75rem; font-weight: 700; color: var(--primary-600);">${item.open_issues}</td>
            <td style="padding: 0.75rem; font-weight: 700; color: var(--color-resolved);">${item.resolved_issues}</td>
            <td style="padding: 0.75rem;">${item.critical_issues > 0 ? `<span class="badge badge-critical">${item.critical_issues}</span>` : '0'}</td>
            <td style="padding: 0.75rem;">${item.overdue_issues > 0 ? `<span class="badge badge-critical">${item.overdue_issues}</span>` : '0'}</td>
          </tr>
        `).join('');
      }

      // Render Charts
      if (trendsRes.success) {
        const tdata = trendsRes.data;

        // Status Donut
        const statusLabels = tdata.status_distribution.map(s => s.status.toUpperCase());
        const statusCounts = tdata.status_distribution.map(s => s.count);
        Charts.renderDonutChart('chart-status-donut', statusLabels, statusCounts, ['#3b82f6', '#8b5cf6', '#f59e0b', '#10b981', '#64748b']);

        // Priority Donut
        const prioLabels = tdata.priority_distribution.map(p => p.priority.toUpperCase());
        const prioCounts = tdata.priority_distribution.map(p => p.count);
        Charts.renderDonutChart('chart-priority-donut', prioLabels, prioCounts, ['#ef4444', '#f97316', '#eab308', '#10b981']);
      }

    } catch (e) {
      console.error('Error loading productivity analytics:', e);
    }
  }
};
