/* ==========================================================================
   Global Universal Search Module JS
   ========================================================================== */

const Search = {
  async queryGlobal(term) {
    if (!term || term.length < 2) return null;
    try {
      const res = await API.get('/search/', { q: term });
      return res.data;
    } catch (e) {
      console.error('Global search error:', e);
      return null;
    }
  }
};
