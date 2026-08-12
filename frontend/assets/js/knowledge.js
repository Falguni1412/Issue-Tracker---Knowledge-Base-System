/* ==========================================================================
   Knowledge Base Platform & Developer Documentation Reader JS
   ========================================================================== */

const KnowledgeView = {
  currentArticleId: null,

  async render(container, articleId = null) {
    if (articleId) {
      await this.renderArticleDetail(container, articleId);
      return;
    }

    container.innerHTML = `
      <div style="padding: 1.5rem; max-width: 1200px; margin: 0 auto;">
        
        <!-- Knowledge Base Hero -->
        <div class="kb-hero">
          <h1>Technical Knowledge Base</h1>
          <p>Find instant solutions, troubleshooting guides, API documentation, and recurring problem resolutions.</p>
          <div class="kb-search-box">
            <i class="bi bi-search" style="position: absolute; left: 1.2rem; top: 14px; font-size: 1.1rem; color: var(--text-muted);"></i>
            <input type="text" id="kb-search-input" class="form-control" placeholder="Search knowledge articles by title, error code, or tag...">
          </div>
        </div>

        <!-- Categories Section -->
        <h2 style="font-size: 1.25rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-grid-3x3-gap" style="color: var(--primary-600);"></i> Browse by Category</h2>
        <div class="kb-categories-grid" id="kb-categories-root">
          <div class="card skeleton" style="height: 100px;"></div>
          <div class="card skeleton" style="height: 100px;"></div>
          <div class="card skeleton" style="height: 100px;"></div>
        </div>

        <!-- Popular & Recent Grid -->
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin-top: 1rem;">
          <!-- Popular Articles -->
          <div class="card">
            <h3 style="font-size: 1.1rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-fire" style="color: #f97316;"></i> Frequently Accessed Solutions</h3>
            <div id="popular-articles-root">
              <div class="skeleton" style="height: 50px; margin-bottom: 0.5rem;"></div>
              <div class="skeleton" style="height: 50px;"></div>
            </div>
          </div>

          <!-- Recently Updated Articles -->
          <div class="card">
            <h3 style="font-size: 1.1rem; font-weight: 700; margin-bottom: 1rem;"><i class="bi bi-clock" style="color: var(--primary-600);"></i> Recently Updated</h3>
            <div id="recent-articles-root">
              <div class="skeleton" style="height: 50px; margin-bottom: 0.5rem;"></div>
              <div class="skeleton" style="height: 50px;"></div>
            </div>
          </div>
        </div>

      </div>
    `;

    this.bindSearchEvents();
    await this.loadHomeData();
  },

  bindSearchEvents() {
    const input = document.getElementById('kb-search-input');
    if (!input) return;

    let timeout;
    input.addEventListener('input', (e) => {
      clearTimeout(timeout);
      const query = e.target.value.trim();
      if (query.length >= 2) {
        timeout = setTimeout(() => this.searchArticles(query), 300);
      } else if (query.length === 0) {
        this.loadHomeData();
      }
    });
  },

  async loadHomeData() {
    try {
      const [cats, pop, rec] = await Promise.all([
        API.get('/issues/categories/'),
        API.get('/kb/articles/popular/'),
        API.get('/kb/articles/recent/')
      ]);

      // Render Categories
      const catRoot = document.getElementById('kb-categories-root');
      if (catRoot) {
        catRoot.innerHTML = cats.data.map(c => `
          <div class="card card-hover category-card" onclick="KnowledgeView.filterByCategory(${c.id})" style="cursor: pointer;">
            <div style="display: flex; align-items: center; justify-content: space-between;">
              <span style="font-weight: 700; font-size: 1rem; color: var(--text-main);">${c.name}</span>
              <span class="badge" style="background: rgba(99,102,241,0.1); color: var(--primary-600);">${c.issue_count} docs</span>
            </div>
            <p style="font-size: 0.8rem; color: var(--text-muted);">${c.description || 'Articles and troubleshooting steps.'}</p>
          </div>
        `).join('');
      }

      // Render Popular Articles
      const popRoot = document.getElementById('popular-articles-root');
      if (popRoot) {
        popRoot.innerHTML = pop.data.map(a => `
          <div style="display: flex; align-items: center; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid var(--border-color);">
            <div>
              <a href="#knowledge?article=${a.id}" style="font-weight: 600; font-size: 0.9rem; color: var(--text-main);">${a.title}</a>
              <div style="font-size: 0.75rem; color: var(--text-muted);">${a.reading_time} min read • ${a.view_count} views</div>
            </div>
            ${a.helpfulness_ratio ? `<span class="badge badge-resolved"><i class="bi bi-hand-thumbs-up"></i> ${a.helpfulness_ratio}%</span>` : ''}
          </div>
        `).join('');
      }

      // Render Recent Articles
      const recRoot = document.getElementById('recent-articles-root');
      if (recRoot) {
        recRoot.innerHTML = rec.data.map(a => `
          <div style="display: flex; align-items: center; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid var(--border-color);">
            <div>
              <a href="#knowledge?article=${a.id}" style="font-weight: 600; font-size: 0.9rem; color: var(--text-main);">${a.title}</a>
              <div style="font-size: 0.75rem; color: var(--text-muted);">Updated ${Utils.timeAgo(a.updated_at)}</div>
            </div>
            <span style="font-size: 0.75rem; color: var(--text-muted);">${a.category ? a.category.name : ''}</span>
          </div>
        `).join('');
      }

    } catch (e) {
      console.error('Error loading KB home:', e);
    }
  },

  async searchArticles(query) {
    try {
      const res = await API.get('/kb/articles/', { search: query });
      const articles = res.data || [];

      const popRoot = document.getElementById('popular-articles-root');
      if (popRoot) {
        popRoot.innerHTML = `<h4 style="margin-bottom: 0.5rem;">Search Results for "${query}" (${articles.length})</h4>` +
          articles.map(a => `
            <div style="padding: 0.5rem 0; border-bottom: 1px solid var(--border-color);">
              <a href="#knowledge?article=${a.id}" style="font-weight: 600; color: var(--text-main);">${a.title}</a>
              <p style="font-size: 0.8rem; color: var(--text-muted);">${a.summary}</p>
            </div>
          `).join('');
      }
    } catch (e) {
      console.error(e);
    }
  },

  async renderArticleDetail(container, articleId) {
    container.innerHTML = `<div style="padding: 2rem;"><div class="skeleton" style="height: 400px;"></div></div>`;

    try {
      const res = await API.get(`/kb/articles/${articleId}/`);
      const article = res.data;

      // Extract markdown code blocks into highlighted code containers
      let formattedBody = article.body
        .replace(/```(\w+)?\n([\s\S]*?)```/g, (match, lang, code) => {
          return `
            <pre>
              <button class="copy-code-btn" onclick="navigator.clipboard.writeText(\`${code.replace(/`/g, '\\`')}\`); Utils.showToast('Code copied to clipboard!', 'success');">Copy</button>
              <code>${code.replace(/</g, '&lt;').replace(/>/g, '&gt;')}</code>
            </pre>
          `;
        })
        .replace(/^## (.*$)/gim, '<h2 id="$1">$1</h2>')
        .replace(/^### (.*$)/gim, '<h3>$1</h3>')
        .replace(/\n/g, '<br>');

      container.innerHTML = `
        <div style="padding: 2rem; max-width: 1100px; margin: 0 auto;">
          
          <a href="#knowledge" class="btn btn-subtle btn-sm" style="margin-bottom: 1.5rem;"><i class="bi bi-arrow-left"></i> Back to Knowledge Base</a>

          <div class="article-layout">
            <!-- Left TOC Sidebar -->
            <div class="article-toc">
              <div style="font-size: 0.8rem; font-weight: 700; text-transform: uppercase; color: var(--text-muted); margin-bottom: 0.75rem;">Table of Contents</div>
              <ul style="list-style: none; font-size: 0.85rem; display: flex; flex-direction: column; gap: 0.4rem;" id="toc-list">
                <li><a href="#" onclick="window.scrollTo({top: 0, behavior: 'smooth'}); return false;">Overview & Problem</a></li>
                <li><a href="#" onclick="return false;">Step-by-Step Resolution</a></li>
                <li><a href="#" onclick="return false;">Verification</a></li>
              </ul>

              <div style="margin-top: 2rem; border-top: 1px solid var(--border-color); padding-top: 1rem; font-size: 0.8rem; color: var(--text-muted);">
                <div><strong>Author:</strong> ${article.author ? article.author.full_name : 'Author'}</div>
                <div><strong>Reading time:</strong> ${article.reading_time} mins</div>
                <div><strong>Last updated:</strong> ${Utils.formatDate(article.updated_at)}</div>
              </div>
            </div>

            <!-- Right Main Article Body -->
            <div>
              <div class="article-content">
                <div style="display: flex; gap: 0.5rem; margin-bottom: 0.5rem;">
                  <span class="badge" style="background: var(--primary-100); color: var(--primary-700);">${article.category ? article.category.name : 'Documentation'}</span>
                  ${article.source_issue ? `<span class="badge badge-resolved"><i class="bi bi-check-circle"></i> Converted from Issue #${article.source_issue}</span>` : ''}
                </div>

                <h1>${article.title}</h1>
                <p style="font-size: 1.05rem; color: var(--text-muted); border-bottom: 1px solid var(--border-color); padding-bottom: 1rem; margin-bottom: 1.5rem;">${article.summary}</p>

                <div>${formattedBody}</div>

                <!-- Helpful / Not Helpful Feedback Widget -->
                <div class="article-feedback-box">
                  <div>
                    <strong style="font-size: 0.95rem;">Was this article helpful?</strong>
                    <div style="font-size: 0.8rem; color: var(--text-muted);">${article.helpful_count} of ${article.helpful_count + article.not_helpful_count} people found this helpful</div>
                  </div>
                  <div style="display: flex; gap: 0.5rem;">
                    <button class="btn btn-secondary btn-sm" onclick="KnowledgeView.sendFeedback(${article.id}, 'helpful')" ${article.user_vote === 'helpful' ? 'style="border-color: var(--color-resolved); color: var(--color-resolved);"' : ''}>
                      <i class="bi bi-hand-thumbs-up"></i> Helpful
                    </button>
                    <button class="btn btn-secondary btn-sm" onclick="KnowledgeView.sendFeedback(${article.id}, 'not_helpful')" ${article.user_vote === 'not_helpful' ? 'style="border-color: var(--priority-critical); color: var(--priority-critical);"' : ''}>
                      <i class="bi bi-hand-thumbs-down"></i> Not Helpful
                    </button>
                  </div>
                </div>

              </div>
            </div>
          </div>

        </div>
      `;

    } catch (e) {
      container.innerHTML = `<div style="padding: 2rem; color: var(--priority-critical);">Failed to load article: ${e.message}</div>`;
    }
  },

  async sendFeedback(articleId, vote) {
    try {
      const res = await API.post(`/kb/articles/${articleId}/feedback/`, { vote });
      if (res.success) {
        Utils.showToast('Thank you for your feedback!', 'success');
        this.renderArticleDetail(document.getElementById('app-container'), articleId);
      }
    } catch (e) {
      Utils.showToast(e.message, 'error');
    }
  }
};
