/* ==========================================================================
   Productivity-First 3-Pane Split Issue Workspace JS
   ========================================================================== */

const IssuesView = {
  currentFilters: {
    status: '',
    priority: '',
    category: '',
    search: '',
    is_overdue: false,
  },
  selectedIssueId: null,
  issuesList: [],
  categories: [],
  users: [],

  async render(container) {
    container.innerHTML = `
      <div class="issue-workspace">
        
        <!-- Left Pane: Filters & Facets -->
        <div class="pane-left">
          <div style="font-weight: 700; font-size: 0.9rem; margin-bottom: 1rem; display: flex; align-items: center; justify-content: space-between;">
            <span><i class="bi bi-funnel"></i> Filters</span>
            <button class="btn btn-subtle btn-sm" id="btn-reset-filters" style="font-size: 0.75rem;">Reset</button>
          </div>

          <!-- Quick Views -->
          <div class="filter-group">
            <div class="filter-title">Quick Views</div>
            <div class="filter-item active" data-filter="all"><span><i class="bi bi-inbox"></i> All Issues</span></div>
            <div class="filter-item" data-filter="my_issues"><span><i class="bi bi-person-check"></i> Assigned to Me</span></div>
            <div class="filter-item" data-filter="overdue"><span><i class="bi bi-clock-history" style="color: var(--priority-critical);"></i> Overdue</span></div>
            <div class="filter-item" data-filter="critical"><span><i class="bi bi-lightning-charge" style="color: var(--priority-critical);"></i> Critical Priority</span></div>
          </div>

          <!-- Status Facet -->
          <div class="filter-group">
            <div class="filter-title">Status</div>
            <div class="filter-item" data-status="open"><span>Open</span></div>
            <div class="filter-item" data-status="in_progress"><span>In Progress</span></div>
            <div class="filter-item" data-status="pending"><span>Pending Review</span></div>
            <div class="filter-item" data-status="resolved"><span>Resolved</span></div>
            <div class="filter-item" data-status="closed"><span>Closed</span></div>
          </div>

          <!-- Priority Facet -->
          <div class="filter-group">
            <div class="filter-title">Priority</div>
            <div class="filter-item" data-priority="critical"><span>🔴 Critical</span></div>
            <div class="filter-item" data-priority="high"><span>🟠 High</span></div>
            <div class="filter-item" data-priority="medium"><span>🟡 Medium</span></div>
            <div class="filter-item" data-priority="low"><span>🟢 Low</span></div>
          </div>

          <!-- Category Facet -->
          <div class="filter-group">
            <div class="filter-title">Category</div>
            <div id="category-facets-list"></div>
          </div>
        </div>

        <!-- Center Pane: Ticket List -->
        <div class="pane-center">
          <div class="ticket-list-header">
            <div style="position: relative; flex: 1;">
              <i class="bi bi-search" style="position: absolute; left: 10px; top: 10px; color: var(--text-muted);"></i>
              <input type="text" id="issue-search-input" class="form-control" style="padding-left: 2.2rem;" placeholder="Search ticket title or description...">
            </div>
            <select id="issue-sort-select" class="form-control" style="width: auto;">
              <option value="-created_at">Newest First</option>
              <option value="created_at">Oldest First</option>
              <option value="-priority">Highest Priority</option>
              <option value="due_date">Due Date</option>
            </select>
          </div>

          <div class="ticket-list" id="ticket-list-container">
            <div class="skeleton" style="height: 70px; margin: 0.5rem;"></div>
            <div class="skeleton" style="height: 70px; margin: 0.5rem;"></div>
            <div class="skeleton" style="height: 70px; margin: 0.5rem;"></div>
          </div>
        </div>

        <!-- Right Pane: Selected Ticket Details -->
        <div class="pane-right" id="ticket-detail-container">
          <div style="color: var(--text-muted); text-align: center; margin-top: 5rem;">
            <i class="bi bi-hand-index-thumb" style="font-size: 2.5rem; display: block; margin-bottom: 0.5rem;"></i>
            Select an issue from the list to view full details, comments, and activity timeline.
          </div>
        </div>

      </div>
    `;

    this.bindEvents();
    await this.fetchOptions();
    await this.loadIssues();
  },

  bindEvents() {
    // Search filter input
    const searchInput = document.getElementById('issue-search-input');
    if (searchInput) {
      let timeout;
      searchInput.addEventListener('input', (e) => {
        clearTimeout(timeout);
        timeout = setTimeout(() => {
          this.currentFilters.search = e.target.value;
          this.loadIssues();
        }, 300);
      });
    }

    // Sort select
    document.getElementById('issue-sort-select')?.addEventListener('change', (e) => {
      this.currentFilters.ordering = e.target.value;
      this.loadIssues();
    });

    // Reset filters
    document.getElementById('btn-reset-filters')?.addEventListener('click', () => {
      this.currentFilters = { status: '', priority: '', category: '', search: '', is_overdue: false };
      document.querySelectorAll('.filter-item').forEach(i => i.classList.remove('active'));
      document.querySelector('[data-filter="all"]')?.classList.add('active');
      this.loadIssues();
    });

    // Left pane filter items
    document.querySelector('.pane-left')?.addEventListener('click', (e) => {
      const item = e.target.closest('.filter-item');
      if (!item) return;

      document.querySelectorAll('.filter-item').forEach(i => i.classList.remove('active'));
      item.classList.add('active');

      if (item.dataset.filter === 'all') {
        this.currentFilters = { status: '', priority: '', category: '', search: '' };
      } else if (item.dataset.filter === 'my_issues') {
        this.currentFilters.assignee = Auth.currentUser?.id;
      } else if (item.dataset.filter === 'overdue') {
        this.currentFilters.is_overdue = true;
      } else if (item.dataset.filter === 'critical') {
        this.currentFilters.priority = 'critical';
      } else if (item.dataset.status) {
        this.currentFilters.status = item.dataset.status;
      } else if (item.dataset.priority) {
        this.currentFilters.priority = item.dataset.priority;
      } else if (item.dataset.category) {
        this.currentFilters.category = item.dataset.category;
      }

      this.loadIssues();
    });
  },

  async fetchOptions() {
    try {
      const [cats, ulist] = await Promise.all([
        API.get('/issues/categories/'),
        API.get('/users/brief/')
      ]);
      this.categories = cats.data || [];
      this.users = ulist.data || [];

      // Render category facets
      const catFacetContainer = document.getElementById('category-facets-list');
      if (catFacetContainer) {
        catFacetContainer.innerHTML = this.categories.map(c => `
          <div class="filter-item" data-category="${c.id}">
            <span>${c.name}</span>
            <span class="badge" style="background: var(--bg-subtle); color: var(--text-muted);">${c.issue_count}</span>
          </div>
        `).join('');
      }

      // Populate create issue modal dropdowns
      const catSelect = document.getElementById('create-issue-category');
      const assignSelect = document.getElementById('create-issue-assignee');
      if (catSelect) {
        catSelect.innerHTML = `<option value="">Select Category</option>` +
          this.categories.map(c => `<option value="${c.id}">${c.name}</option>`).join('');
      }
      if (assignSelect) {
        assignSelect.innerHTML = `<option value="">Unassigned</option>` +
          this.users.map(u => `<option value="${u.id}">${u.full_name} (${u.role})</option>`).join('');
      }

    } catch (e) {
      console.error('Failed to load filter categories/users:', e);
    }
  },

  async loadIssues() {
    const listContainer = document.getElementById('ticket-list-container');
    if (!listContainer) return;

    try {
      const res = await API.get('/issues/', this.currentFilters);
      this.issuesList = res.data || [];

      if (this.issuesList.length === 0) {
        listContainer.innerHTML = `
          <div style="text-align: center; padding: 3rem 1rem; color: var(--text-muted);">
            <i class="bi bi-inbox" style="font-size: 2rem; display: block; margin-bottom: 0.5rem;"></i>
            No issues found matching current filters.
          </div>
        `;
        return;
      }

      listContainer.innerHTML = this.issuesList.map(issue => `
        <div class="ticket-item ${this.selectedIssueId === issue.id ? 'selected' : ''}" onclick="IssuesView.selectIssue(${issue.id})">
          <div class="ticket-title">#${issue.id} — ${issue.title}</div>
          <div class="ticket-meta">
            ${Utils.statusBadge(issue.status)}
            ${Utils.priorityBadge(issue.priority)}
            <span>${issue.category ? issue.category.name : 'Uncategorized'}</span>
            <span style="margin-left: auto;">${Utils.timeAgo(issue.created_at)}</span>
          </div>
        </div>
      `).join('');

      // Auto select first issue if none selected
      if (!this.selectedIssueId && this.issuesList.length > 0) {
        this.selectIssue(this.issuesList[0].id);
      }

    } catch (err) {
      listContainer.innerHTML = `<div style="padding: 1rem; color: var(--priority-critical);">Error loading issues: ${err.message}</div>`;
    }
  },

  async selectIssue(issueId) {
    this.selectedIssueId = issueId;

    // Highlight selected item in list
    document.querySelectorAll('.ticket-item').forEach(el => el.classList.remove('selected'));

    const detailContainer = document.getElementById('ticket-detail-container');
    if (!detailContainer) return;

    detailContainer.innerHTML = `<div class="skeleton" style="height: 300px;"></div>`;

    try {
      const [res, timelineRes] = await Promise.all([
        API.get(`/issues/${issueId}/`),
        API.get(`/issues/${issueId}/timeline/`)
      ]);
      const issue = res.data;
      const timeline = timelineRes.data || [];

      detailContainer.innerHTML = `
        <!-- Detail Header -->
        <div>
          <div style="display: flex; align-items: center; gap: 0.5rem; margin-bottom: 0.5rem;">
            <span style="font-size: 0.85rem; font-weight: 700; color: var(--text-muted);">ISSUE #${issue.id}</span>
            ${Utils.statusBadge(issue.status)}
            ${Utils.priorityBadge(issue.priority)}
            ${issue.is_overdue ? `<span class="badge badge-critical"><i class="bi bi-clock-history"></i> OVERDUE</span>` : ''}
          </div>
          <h2 style="font-size: 1.25rem; font-weight: 800; color: var(--text-main); margin-bottom: 0.75rem;">${issue.title}</h2>
        </div>

        <!-- Quick Controls Toolbar -->
        <div style="display: flex; gap: 0.5rem; flex-wrap: wrap; background: var(--bg-subtle); padding: 0.75rem; border-radius: var(--radius-md);">
          <div>
            <label style="font-size: 0.7rem; font-weight: 700; color: var(--text-muted); display: block;">STATUS</label>
            <select onchange="IssuesView.updateStatus(${issue.id}, this.value)" class="form-control" style="font-size: 0.8rem; padding: 0.2rem 0.5rem;">
              <option value="open" ${issue.status === 'open' ? 'selected' : ''}>Open</option>
              <option value="in_progress" ${issue.status === 'in_progress' ? 'selected' : ''}>In Progress</option>
              <option value="pending" ${issue.status === 'pending' ? 'selected' : ''}>Pending Review</option>
              <option value="resolved" ${issue.status === 'resolved' ? 'selected' : ''}>Resolved</option>
              <option value="closed" ${issue.status === 'closed' ? 'selected' : ''}>Closed</option>
            </select>
          </div>

          <div>
            <label style="font-size: 0.7rem; font-weight: 700; color: var(--text-muted); display: block;">PRIORITY</label>
            <select onchange="IssuesView.updatePriority(${issue.id}, this.value)" class="form-control" style="font-size: 0.8rem; padding: 0.2rem 0.5rem;">
              <option value="critical" ${issue.priority === 'critical' ? 'selected' : ''}>Critical</option>
              <option value="high" ${issue.priority === 'high' ? 'selected' : ''}>High</option>
              <option value="medium" ${issue.priority === 'medium' ? 'selected' : ''}>Medium</option>
              <option value="low" ${issue.priority === 'low' ? 'selected' : ''}>Low</option>
            </select>
          </div>

          <div>
            <label style="font-size: 0.7rem; font-weight: 700; color: var(--text-muted); display: block;">ASSIGNEE</label>
            <select onchange="IssuesView.assignUser(${issue.id}, this.value)" class="form-control" style="font-size: 0.8rem; padding: 0.2rem 0.5rem;">
              <option value="">Unassigned</option>
              ${this.users.map(u => `<option value="${u.id}" ${issue.assignee && issue.assignee.id === u.id ? 'selected' : ''}>${u.full_name}</option>`).join('')}
            </select>
          </div>
        </div>

        <!-- Signature Feature: Convert Resolved Issue to KB Article -->
        ${(issue.status === 'resolved' || issue.status === 'closed') ? `
          <button class="btn btn-primary btn-sm" onclick="IssuesView.openConvertModal(${issue.id})" style="background: var(--color-resolved); border: none;">
            <i class="bi bi-journal-plus"></i> Convert to Knowledge Article
          </button>
        ` : ''}

        <!-- Description Box -->
        <div style="background: var(--bg-surface-hover); padding: 1rem; border-radius: var(--radius-md); font-size: 0.9rem; line-height: 1.6; border: 1px solid var(--border-color);">
          <strong style="display: block; font-size: 0.8rem; color: var(--text-muted); margin-bottom: 0.35rem;">DESCRIPTION</strong>
          ${issue.description.replace(/\n/g, '<br>')}
        </div>

        <!-- Comments & Activity Timeline -->
        <div>
          <h4 style="font-size: 0.95rem; font-weight: 700; margin-bottom: 0.75rem;"><i class="bi bi-chat-left-text"></i> Discussion & Comments (${issue.comments ? issue.comments.length : 0})</h4>
          
          <div style="display: flex; flex-direction: column; gap: 0.75rem; margin-bottom: 1rem;">
            ${issue.comments && issue.comments.length > 0 ? issue.comments.map(c => `
              <div style="background: var(--bg-subtle); padding: 0.75rem; border-radius: var(--radius-md); font-size: 0.85rem;">
                <div style="display: flex; justify-content: space-between; font-weight: 600; margin-bottom: 0.25rem;">
                  <span>${c.author ? c.author.full_name : 'User'}</span>
                  <span style="color: var(--text-muted); font-weight: normal; font-size: 0.75rem;">${Utils.timeAgo(c.created_at)}</span>
                </div>
                <div>${c.body}</div>
              </div>
            `).join('') : '<div style="font-size: 0.8rem; color: var(--text-muted);">No comments yet.</div>'}
          </div>

          <!-- Add Comment Form -->
          <form onsubmit="IssuesView.postComment(event, ${issue.id})" style="display: flex; gap: 0.5rem;">
            <input type="text" id="comment-input-${issue.id}" class="form-control" placeholder="Add a comment..." required>
            <button type="submit" class="btn btn-primary btn-sm">Send</button>
          </form>
        </div>

        <!-- Visual Timeline -->
        <div>
          <h4 style="font-size: 0.95rem; font-weight: 700; margin-top: 1rem; margin-bottom: 0.5rem;"><i class="bi bi-clock-history"></i> Activity Timeline</h4>
          <div class="timeline">
            ${timeline.map(t => `
              <div class="timeline-item">
                <div class="timeline-dot"></div>
                <div>
                  <strong>${t.user ? t.user.full_name : 'System'}</strong> ${t.action_display}
                  ${t.new_value ? `<span style="color: var(--text-muted);">(${t.new_value})</span>` : ''}
                  <div style="font-size: 0.75rem; color: var(--text-subtle);">${Utils.timeAgo(t.created_at)}</div>
                </div>
              </div>
            `).join('')}
          </div>
        </div>
      `;

    } catch (err) {
      detailContainer.innerHTML = `<div style="color: var(--priority-critical);">Error: ${err.message}</div>`;
    }
  },

  async updateStatus(issueId, status) {
    try {
      const res = await API.post(`/issues/${issueId}/change-status/`, { status });
      if (res.success) {
        Utils.showToast(`Status updated to ${status}`, 'success');
        this.loadIssues();
      }
    } catch (e) {
      Utils.showToast(e.message, 'error');
    }
  },

  async updatePriority(issueId, priority) {
    try {
      const res = await API.post(`/issues/${issueId}/change-priority/`, { priority });
      if (res.success) {
        Utils.showToast(`Priority updated to ${priority}`, 'success');
        this.loadIssues();
      }
    } catch (e) {
      Utils.showToast(e.message, 'error');
    }
  },

  async assignUser(issueId, assignee_id) {
    try {
      const res = await API.post(`/issues/${issueId}/assign/`, { assignee_id });
      if (res.success) {
        Utils.showToast('Assignee updated.', 'success');
        this.loadIssues();
      }
    } catch (e) {
      Utils.showToast(e.message, 'error');
    }
  },

  async postComment(event, issueId) {
    event.preventDefault();
    const input = document.getElementById(`comment-input-${issueId}`);
    if (!input || !input.value.trim()) return;

    try {
      await API.post('/issues/comments/', { issue: issueId, body: input.value.trim() });
      input.value = '';
      Utils.showToast('Comment posted.', 'success');
      this.selectIssue(issueId);
    } catch (e) {
      Utils.showToast(e.message, 'error');
    }
  },

  async openConvertModal(issueId) {
    try {
      const res = await API.post(`/issues/${issueId}/convert-to-kb/`);
      if (res.success) {
        const data = res.data;
        document.getElementById('convert-source-issue-id').value = data.source_issue_id;
        document.getElementById('convert-kb-title').value = data.suggested_title;
        document.getElementById('convert-kb-body').value = data.body;
        
        const catSelect = document.getElementById('convert-kb-category');
        if (catSelect) {
          catSelect.innerHTML = this.categories.map(c => `<option value="${c.id}" ${c.id === data.category_id ? 'selected' : ''}>${c.name}</option>`).join('');
        }
        
        Utils.openModal('modal-convert-kb');
      }
    } catch (e) {
      Utils.showToast(e.message, 'error');
    }
  }
};

// Handle convert to KB modal submission
document.getElementById('form-convert-kb')?.addEventListener('submit', async (e) => {
  e.preventDefault();
  const source_issue_id = document.getElementById('convert-source-issue-id').value;
  const title = document.getElementById('convert-kb-title').value;
  const body = document.getElementById('convert-kb-body').value;
  const category_id = document.getElementById('convert-kb-category').value;

  try {
    const res = await API.post('/kb/articles/', {
      title,
      body,
      category_id,
      source_issue_id,
      status: 'published'
    });
    if (res.success) {
      Utils.closeModal('modal-convert-kb');
      Utils.showToast('Knowledge Base Article Published successfully!', 'success');
      window.location.hash = '#knowledge';
    }
  } catch (err) {
    Utils.showToast(err.message, 'error');
  }
});
