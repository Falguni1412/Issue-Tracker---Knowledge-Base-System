/* ==========================================================================
   Main Application Router & Bootstrap JS
   ========================================================================== */

const App = {
  async init() {
    Utils.initTheme();
    await Auth.init();
    CommandPalette.init();

    window.addEventListener('hashchange', () => this.handleRoute());
    this.handleRoute();

    this.bindCreateIssueForm();
  },

  async handleRoute() {
    const hash = window.location.hash || '#dashboard';
    const container = document.getElementById('app-container');
    if (!container) return;

    // Highlight nav link
    document.querySelectorAll('#main-nav .nav-link').forEach(link => {
      const page = link.dataset.page;
      if (hash.startsWith(`#${page}`)) {
        link.classList.add('active');
        link.style.color = 'var(--primary-600)';
        link.style.fontWeight = '600';
      } else {
        link.classList.remove('active');
        link.style.color = 'var(--text-muted)';
        link.style.fontWeight = 'normal';
      }
    });

    if (hash.startsWith('#issues')) {
      await IssuesView.render(container);
    } else if (hash.startsWith('#knowledge')) {
      const params = new URLSearchParams(hash.split('?')[1] || '');
      const articleId = params.get('article');
      await KnowledgeView.render(container, articleId);
    } else if (hash.startsWith('#productivity')) {
      await ProductivityView.render(container);
    } else {
      await DashboardView.render(container);
    }
  },

  bindCreateIssueForm() {
    // Open trigger button
    document.getElementById('btn-create-issue-trigger')?.addEventListener('click', () => {
      Utils.openModal('modal-create-issue');
    });

    // Search-Before-You-Solve: live KB suggestions while user types title or description
    const titleInput = document.getElementById('create-issue-title');
    const descInput = document.getElementById('create-issue-description');
    const suggestionsPanel = document.getElementById('live-kb-suggestions');

    const fetchKBSuggestions = async () => {
      const text = `${titleInput?.value || ''} ${descInput?.value || ''}`.trim();
      if (text.length < 3) {
        if (suggestionsPanel) suggestionsPanel.innerHTML = `<div style="font-size: 0.8rem; color: var(--text-muted); text-align: center; padding: 0.5rem;">Start typing to see relevant solutions...</div>`;
        return;
      }

      try {
        const res = await API.get('/kb/articles/suggest/', { q: text });
        const articles = res.data || [];

        if (articles.length === 0) {
          suggestionsPanel.innerHTML = `<div style="font-size: 0.8rem; color: var(--text-muted); padding: 0.5rem;">No matching KB articles found.</div>`;
          return;
        }

        suggestionsPanel.innerHTML = articles.map(a => `
          <div style="padding: 0.5rem 0; border-bottom: 1px solid var(--border-color);">
            <a href="#knowledge?article=${a.id}" target="_blank" style="font-weight: 600; font-size: 0.85rem; color: var(--primary-600); text-decoration: none;">
              <i class="bi bi-file-earmark-text"></i> ${a.title}
            </a>
            <div style="font-size: 0.75rem; color: var(--text-muted); margin-top: 0.2rem;">${a.summary.slice(0, 90)}...</div>
          </div>
        `).join('');
      } catch (e) {
        console.error('Failed to load live KB suggestions:', e);
      }
    };

    let debounce;
    const handleInput = () => {
      clearTimeout(debounce);
      debounce = setTimeout(fetchKBSuggestions, 300);
    };

    titleInput?.addEventListener('input', handleInput);
    descInput?.addEventListener('input', handleInput);

    // Form submission
    document.getElementById('form-create-issue')?.addEventListener('submit', async (e) => {
      e.preventDefault();
      const title = document.getElementById('create-issue-title').value;
      const description = document.getElementById('create-issue-description').value;
      const category_id = document.getElementById('create-issue-category').value || null;
      const priority = document.getElementById('create-issue-priority').value;
      const assignee_id = document.getElementById('create-issue-assignee').value || null;
      const due_date = document.getElementById('create-issue-due-date').value || null;

      try {
        const res = await API.post('/issues/', {
          title,
          description,
          category_id,
          priority,
          assignee_id,
          due_date
        });

        if (res.success) {
          Utils.closeModal('modal-create-issue');
          Utils.showToast(`Issue #${res.data.id} created successfully!`, 'success');
          e.target.reset();
          if (window.location.hash.startsWith('#issues')) {
            IssuesView.loadIssues();
          } else {
            window.location.hash = '#issues';
          }
        }
      } catch (err) {
        Utils.showToast(err.message || 'Failed to create issue', 'error');
      }
    });
  }
};

// Bootstrap when DOM ready
document.addEventListener('DOMContentLoaded', () => App.init());
