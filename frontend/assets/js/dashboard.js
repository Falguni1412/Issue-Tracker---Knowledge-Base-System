/* ==========================================================================
   Dashboard Page — Command-Center Style SaaS Workspace
   ========================================================================== */

const DashboardView = {
  async render(container) {
    container.innerHTML = `
      <div style="padding: 1.5rem; max-width: 1400px; margin: 0 auto;">
        
        <!-- Header Banner -->
        <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 1.5rem;">
          <div>
            <h1 style="font-size: 1.6rem; font-weight: 800;">Command Center</h1>
            <p style="color: var(--text-muted); font-size: 0.9rem;">Overview of live system health, open tickets, team workload, and knowledge base metrics.</p>
          </div>
          <div style="display: flex; gap: 0.75rem;">
            <button class="btn btn-secondary btn-sm" id="dash-refresh-btn"><i class="bi bi-arrow-clockwise"></i> Refresh</button>
            <button class="btn btn-primary btn-sm" onclick="Utils.openModal('modal-create-issue')"><i class="bi bi-plus-lg"></i> Create Ticket</button>
          </div>
        </div>

        <!-- KPI Cards Grid -->
        <div class="dashboard-grid" id="kpi-cards-root">
          <div class="card skeleton" style="height: 90px;"></div>
          <div class="card skeleton" style="height: 90px;"></div>
          <div class="card skeleton" style="height: 90px;"></div>
          <div class="card skeleton" style="height: 90px;"></div>
        </div>

        <!-- Charts Grid -->
        <div class="charts-grid">
          <!-- Resolution Trend Chart -->
          <div class="card">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 1rem;">
              <h3 style="font-size: 1.05rem; font-weight: 700;"><i class="bi bi-graph-up-arrow" style="color: var(--primary-600);"></i> Resolution Velocity (Last 14 Days)</h3>
              <span style="font-size: 0.8rem; color: var(--text-muted);">Real-time trend</span>
            </div>
            <div id="chart-resolution-trend" style="min-height: 280px;"></div>
          </div>

          <!-- Recently Resolved Tickets Card -->
          <div class="card">
            <h3 style="font-size: 1.05rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-check2-circle" style="color: var(--color-resolved);"></i> Recently Resolved</h3>
            <div id="recently-resolved-list" style="display: flex; flex-direction: column; gap: 0.75rem;">
              <div class="skeleton" style="height: 48px;"></div>
              <div class="skeleton" style="height: 48px;"></div>
              <div class="skeleton" style="height: 48px;"></div>
            </div>
          </div>
        </div>

        <!-- Bottom Grid: Recent Activity Stream & System Health -->
        <div style="display: grid; grid-template-columns: 2fr 1fr; gap: 1.25rem;">
          <div class="card">
            <h3 style="font-size: 1.05rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-clock-history"></i> Live Activity Stream</h3>
            <div class="timeline" id="dashboard-activity-timeline">
              <div class="skeleton" style="height: 32px;"></div>
              <div class="skeleton" style="height: 32px;"></div>
            </div>
          </div>

          <div class="card" style="background: var(--bg-subtle);">
            <h3 style="font-size: 1rem; font-weight: 700; margin-bottom: 0.75rem;"><i class="bi bi-lightning-charge" style="color: var(--color-pending);"></i> Support Shortcuts</h3>
            <div style="display: flex; flex-direction: column; gap: 0.5rem;">
              <a href="#issues" class="btn btn-secondary btn-sm" style="justify-content: flex-start;"><i class="bi bi-person-workspace"></i> View Issues Assigned to Me</a>
              <a href="#issues" class="btn btn-secondary btn-sm" style="justify-content: flex-start;"><i class="bi bi-exclamation-triangle" style="color: var(--priority-critical);"></i> View Overdue Critical Issues</a>
              <a href="#knowledge" class="btn btn-secondary btn-sm" style="justify-content: flex-start;"><i class="bi bi-journal-plus"></i> Search Knowledge Articles</a>
            </div>
          </div>
        </div>

      </div>
    `;

    document.getElementById('dash-refresh-btn')?.addEventListener('click', () => this.loadData());
    await this.loadData();
  },

  async loadData() {
    try {
      const res = await API.get('/dashboard/stats/');
      if (!res.success) return;

      const data = res.data;
      const kpis = data.kpis;

      // Render KPI Cards
      const kpiContainer = document.getElementById('kpi-cards-root');
      if (kpiContainer) {
        kpiContainer.innerHTML = `
          <div class="card kpi-card card-hover">
            <div class="kpi-icon kpi-icon-blue"><i class="bi bi-folder2-open"></i></div>
            <div>
              <div class="kpi-value">${kpis.total_open}</div>
              <div class="kpi-label">Open Tickets</div>
            </div>
          </div>

          <div class="card kpi-card card-hover">
            <div class="kpi-icon kpi-icon-red"><i class="bi bi-exclamation-octagon"></i></div>
            <div>
              <div class="kpi-value">${kpis.total_critical}</div>
              <div class="kpi-label">Critical Issues</div>
            </div>
          </div>

          <div class="card kpi-card card-hover">
            <div class="kpi-icon kpi-icon-purple"><i class="bi bi-person-lines-fill"></i></div>
            <div>
              <div class="kpi-value">${kpis.assigned_to_me}</div>
              <div class="kpi-label">Assigned To Me</div>
            </div>
          </div>

          <div class="card kpi-card card-hover">
            <div class="kpi-icon kpi-icon-green"><i class="bi bi-speedometer"></i></div>
            <div>
              <div class="kpi-value">${kpis.avg_resolution_hours ? `${kpis.avg_resolution_hours}h` : 'N/A'}</div>
              <div class="kpi-label">Avg Resolution Time</div>
            </div>
          </div>
        `;
      }

      // Render Trend Chart
      if (data.resolution_trend) {
        Charts.renderResolutionTrend('chart-resolution-trend', data.resolution_trend);
      }

      // Render Recently Resolved
      const resolvedList = document.getElementById('recently-resolved-list');
      if (resolvedList) {
        if (data.recently_resolved.length === 0) {
          resolvedList.innerHTML = `<div style="font-size: 0.85rem; color: var(--text-muted);">No recently resolved issues.</div>`;
        } else {
          resolvedList.innerHTML = data.recently_resolved.map(issue => `
            <div style="display: flex; align-items: center; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid var(--border-color);">
              <div>
                <a href="#issues" onclick="IssuesView.selectIssue(${issue.id})" style="font-weight: 600; font-size: 0.875rem; color: var(--text-main);">#${issue.id} — ${issue.title}</a>
                <div style="font-size: 0.75rem; color: var(--text-muted);">Resolved ${Utils.timeAgo(issue.resolved_at)} by ${issue.assignee ? issue.assignee.full_name : 'Unassigned'}</div>
              </div>
              ${Utils.statusBadge(issue.status)}
            </div>
          `).join('');
        }
      }

      // Render Live Activity Timeline Stream
      const activityTimeline = document.getElementById('dashboard-activity-timeline');
      if (activityTimeline) {
        activityTimeline.innerHTML = data.recent_activity.map(act => `
          <div class="timeline-item">
            <div class="timeline-dot"></div>
            <div>
              <strong style="color: var(--text-main);">${act.user ? act.user.full_name : 'System'}</strong> 
              ${act.action_display} on Issue <a href="#issues" onclick="IssuesView.selectIssue(${act.issue})">#${act.issue}</a>
              ${act.new_value ? `<span style="color: var(--text-muted);">(${act.new_value})</span>` : ''}
              <div style="font-size: 0.75rem; color: var(--text-subtle);">${Utils.timeAgo(act.created_at)}</div>
            </div>
          </div>
        `).join('');
      }

    } catch (err) {
      console.error('Error loading dashboard:', err);
    }
  }
};
