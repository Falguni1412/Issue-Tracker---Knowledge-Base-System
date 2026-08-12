/* ==========================================================================
   Auth Module — Authentication, Login Modal, Session Management
   ========================================================================== */

const Auth = {
  currentUser: null,

  async init() {
    const token = API.getAccessToken();
    if (!token) {
      // Auto-login as default demo user Falguni
      await this.login('falguni@nexus.io', 'Password123!');
      return;
    }

    try {
      const res = await API.get('/auth/me/');
      if (res.success) {
        this.currentUser = res.data;
        this.updateHeaderProfile();
      }
    } catch (err) {
      console.warn('Failed to fetch user session, logging in default user Falguni...');
      await this.login('falguni@nexus.io', 'Password123!');
    }
  },

  async login(email, password) {
    try {
      const res = await API.post('/auth/login/', { email, password });
      if (res.success) {
        API.setTokens(res.data.access, res.data.refresh);
        this.currentUser = res.data.user;
        this.updateHeaderProfile();
        Utils.showToast(`Welcome back, ${this.currentUser.full_name}!`, 'success');
        return true;
      }
    } catch (err) {
      Utils.showToast(err.message || 'Login failed', 'error');
      return false;
    }
  },

  async logout() {
    const refresh = API.getRefreshToken();
    if (refresh) {
      await API.post('/auth/logout/', { refresh }).catch(() => {});
    }
    API.clearTokens();
    this.currentUser = null;
    Utils.showToast('Logged out successfully.', 'info');
    window.location.reload();
  },

  updateHeaderProfile() {
    if (!this.currentUser) return;
    const img = document.getElementById('user-avatar-img');
    const name = document.getElementById('user-display-name');
    const role = document.getElementById('user-role-name');

    if (img) img.src = this.currentUser.avatar_url;
    if (name) name.textContent = this.currentUser.full_name;
    if (role) role.textContent = this.currentUser.role;
  }
};
