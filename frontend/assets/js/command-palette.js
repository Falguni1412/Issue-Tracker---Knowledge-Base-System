/* ==========================================================================
   Command Palette (Ctrl + K) & Power User Overlay JS
   ========================================================================== */

const CommandPalette = {
  selectedIndex: 0,
  actions: [
    { title: 'Create New Support Ticket', icon: 'bi-plus-lg', action: () => Utils.openModal('modal-create-issue'), shortcut: 'Ctrl N' },
    { title: 'Go to Command Center Dashboard', icon: 'bi-speedometer2', action: () => window.location.hash = '#dashboard', shortcut: 'G D' },
    { title: 'Go to Issue Workspace', icon: 'bi-kanban', action: () => window.location.hash = '#issues', shortcut: 'G I' },
    { title: 'Go to Knowledge Base', icon: 'bi-journal-text', action: () => window.location.hash = '#knowledge', shortcut: 'G K' },
    { title: 'Go to Team Analytics', icon: 'bi-graph-up', action: () => window.location.hash = '#productivity', shortcut: 'G A' },
    { title: 'Filter My Assigned Issues', icon: 'bi-person-check', action: () => { window.location.hash = '#issues'; IssuesView.currentFilters.assignee = Auth.currentUser?.id; IssuesView.loadIssues(); } },
    { title: 'Filter Overdue Critical Tickets', icon: 'bi-exclamation-triangle', action: () => { window.location.hash = '#issues'; IssuesView.currentFilters.is_overdue = true; IssuesView.loadIssues(); } },
    { title: 'Toggle Light / Dark Mode', icon: 'bi-moon-stars', action: () => document.getElementById('theme-toggle-btn')?.click() },
  ],

  init() {
    const triggerBtn = document.getElementById('btn-command-palette-trigger');
    const backdrop = document.getElementById('command-palette-backdrop');
    const input = document.getElementById('command-palette-input');

    triggerBtn?.addEventListener('click', () => this.open());

    // Global Ctrl+K shortcut
    document.addEventListener('keydown', (e) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        this.toggle();
      }
    });

    input?.addEventListener('input', (e) => this.renderResults(e.target.value.trim()));

    // Keyboard navigation inside palette
    input?.addEventListener('keydown', (e) => {
      const items = document.querySelectorAll('.command-item');
      if (!items.length) return;

      if (e.key === 'ArrowDown') {
        e.preventDefault();
        this.selectedIndex = (this.selectedIndex + 1) % items.length;
        this.updateSelection(items);
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        this.selectedIndex = (this.selectedIndex - 1 + items.length) % items.length;
        this.updateSelection(items);
      } else if (e.key === 'Enter') {
        e.preventDefault();
        items[this.selectedIndex]?.click();
      }
    });
  },

  open() {
    const backdrop = document.getElementById('command-palette-backdrop');
    const input = document.getElementById('command-palette-input');
    if (!backdrop || !input) return;

    backdrop.classList.add('active');
    input.value = '';
    input.focus();
    this.renderResults('');
  },

  close() {
    const backdrop = document.getElementById('command-palette-backdrop');
    if (backdrop) backdrop.classList.remove('active');
  },

  toggle() {
    const backdrop = document.getElementById('command-palette-backdrop');
    if (backdrop?.classList.contains('active')) {
      this.close();
    } else {
      this.open();
    }
  },

  renderResults(query) {
    const resultsContainer = document.getElementById('command-palette-results');
    if (!resultsContainer) return;

    this.selectedIndex = 0;

    const filtered = this.actions.filter(a => a.title.toLowerCase().includes(query.toLowerCase()));

    if (filtered.length === 0) {
      resultsContainer.innerHTML = `<div style="padding: 1rem; color: var(--text-muted); text-align: center;">No matching commands found.</div>`;
      return;
    }

    resultsContainer.innerHTML = filtered.map((act, idx) => `
      <div class="command-item ${idx === 0 ? 'selected' : ''}" onclick="CommandPalette.executeAction(${this.actions.indexOf(act)})">
        <div style="display: flex; align-items: center; gap: 0.75rem;">
          <i class="bi ${act.icon}" style="font-size: 1.1rem; color: var(--primary-600);"></i>
          <span style="font-weight: 500;">${act.title}</span>
        </div>
        ${act.shortcut ? `<kbd class="command-shortcut">${act.shortcut}</kbd>` : ''}
      </div>
    `).join('');
  },

  updateSelection(items) {
    items.forEach((it, idx) => {
      if (idx === this.selectedIndex) {
        it.classList.add('selected');
        it.scrollIntoView({ block: 'nearest' });
      } else {
        it.classList.remove('selected');
      }
    });
  },

  executeAction(index) {
    this.close();
    this.actions[index]?.action();
  }
};
