/* ==========================================================================
   MovieMate - Vanilla JS Application Logic
   Direct behavioral port of the original React src/App.tsx state machine.
   ========================================================================== */

/* ---------------------------------------------------------------------- */
/* Core state + persistence helpers                                       */
/* ---------------------------------------------------------------------- */

const State = {
  currentUser: null,      // {username, role, name, email}
  currentPage: 'home',
  movies: [],              // full catalog from /api/movies
  filteredMovies: [],
  searchQuery: '',
  quizAnswers: {},
  quizStep: 0,
  recommendations: [],
  resultsLoading: false,
  chatMessages: [],
  watchlist: [],           // array of movie objects
  favorites: [],           // array of movie objects
  history: [],             // recommendation run history
  activeMovieDetail: null,
};

function lsKey(base) {
  const u = State.currentUser ? State.currentUser.username : 'guest';
  return `moviemate_${base}_${u}`;
}

function loadUserScopedState() {
  State.chatMessages = JSON.parse(localStorage.getItem(lsKey('chat')) || '[]');
  State.watchlist = JSON.parse(localStorage.getItem(lsKey('watchlist')) || '[]');
  State.favorites = JSON.parse(localStorage.getItem(lsKey('favorites')) || '[]');
  State.history = JSON.parse(localStorage.getItem(lsKey('history')) || '[]');
}

function persist(base, value) {
  localStorage.setItem(lsKey(base), JSON.stringify(value));
}

/* ---------------------------------------------------------------------- */
/* API helper                                                             */
/* ---------------------------------------------------------------------- */

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { 'Content-Type': 'application/json' },
    ...options,
  });
  let data = null;
  try { data = await res.json(); } catch (e) { data = null; }
  if (!res.ok) {
    const message = (data && data.error) ? data.error : `Request failed (${res.status})`;
    throw new Error(message);
  }
  return data;
}

function logAction(actionType, description) {
  api('/api/actions', {
    method: 'POST',
    body: JSON.stringify({
      username: State.currentUser ? State.currentUser.username : 'Guest',
      actionType,
      description,
    }),
  }).catch(() => {});
}

function toast(message, kind = 'info') {
  const el = document.createElement('div');
  el.className = `fixed top-4 right-4 z-[100] px-4 py-3 rounded-xl text-xs font-bold shadow-2xl border animate-fade-in ${
    kind === 'error'
      ? 'bg-red-600/90 border-red-500 text-white'
      : 'bg-[#111625] border-white/10 text-cyan-300'
  }`;
  el.textContent = message;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 3000);
}

/* ---------------------------------------------------------------------- */
/* Auth                                                                    */
/* ---------------------------------------------------------------------- */

const Auth = {
  switchTab(tab) {
    const signin = document.getElementById('signin-form');
    const signup = document.getElementById('signup-form');
    const tabSignin = document.getElementById('tab-btn-signin');
    const tabSignup = document.getElementById('tab-btn-signup');
    if (tab === 'signin') {
      signin.classList.remove('hidden');
      signup.classList.add('hidden');
      tabSignin.className = 'flex-1 text-center py-2 text-xs md:text-sm font-extrabold tracking-widest uppercase transition-all duration-300 cursor-pointer text-[#E50914] border-b-2 border-[#E50914] pb-2';
      tabSignup.className = 'flex-1 text-center py-2 text-xs md:text-sm font-extrabold tracking-widest uppercase transition-all duration-300 cursor-pointer text-gray-500 hover:text-gray-300';
    } else {
      signup.classList.remove('hidden');
      signin.classList.add('hidden');
      tabSignup.className = 'flex-1 text-center py-2 text-xs md:text-sm font-extrabold tracking-widest uppercase transition-all duration-300 cursor-pointer text-[#E50914] border-b-2 border-[#E50914] pb-2';
      tabSignin.className = 'flex-1 text-center py-2 text-xs md:text-sm font-extrabold tracking-widest uppercase transition-all duration-300 cursor-pointer text-gray-500 hover:text-gray-300';
    }
  },

  async submitLogin(evt) {
    evt.preventDefault();
    const btn = document.getElementById('login-submit-btn');
    const errBox = document.getElementById('login-error');
    errBox.classList.add('hidden');
    const username = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value;

    btn.disabled = true;
    btn.textContent = 'Verifying...';
    try {
      const data = await api('/api/auth/login', { method: 'POST', body: JSON.stringify({ username, password }) });
      Auth._onAuthenticated(data.user);
    } catch (e) {
      document.getElementById('login-error-text').textContent = e.message;
      errBox.classList.remove('hidden');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Sign In';
    }
  },

  async submitSignup(evt) {
    evt.preventDefault();
    const btn = document.getElementById('signup-submit-btn');
    const errBox = document.getElementById('signup-error');
    const okBox = document.getElementById('signup-success');
    errBox.classList.add('hidden');
    okBox.classList.add('hidden');

    const name = document.getElementById('signup-name').value.trim();
    const username = document.getElementById('signup-username').value.trim();
    const password = document.getElementById('signup-password').value;
    const email = document.getElementById('signup-email').value.trim();

    btn.disabled = true;
    btn.textContent = 'Registering...';
    try {
      const data = await api('/api/auth/signup', { method: 'POST', body: JSON.stringify({ name, username, password, email }) });
      document.getElementById('signup-success-text').textContent = 'Account created! Signing you in...';
      okBox.classList.remove('hidden');
      setTimeout(() => Auth._onAuthenticated(data.user), 700);
    } catch (e) {
      document.getElementById('signup-error-text').textContent = e.message;
      errBox.classList.remove('hidden');
    } finally {
      btn.disabled = false;
      btn.textContent = 'Register Profile';
    }
  },

  _onAuthenticated(user) {
    State.currentUser = user;
    localStorage.setItem('moviemate_user', JSON.stringify(user));
    loadUserScopedState();
    App.enterApp();
  },

  logout() {
    logAction('logout', 'Logged out of the session.');
    localStorage.removeItem('moviemate_user');
    State.currentUser = null;
    document.getElementById('moviemate-root').classList.add('hidden');
    document.getElementById('login-screen-root').classList.remove('hidden');
    document.getElementById('signin-form').reset();
  },
};

/* ---------------------------------------------------------------------- */
/* Navigation                                                              */
/* ---------------------------------------------------------------------- */

const NAV_ITEMS = [
  { id: 'home', label: 'Discover', icon: 'compass' },
  { id: 'quiz', label: 'AI Quiz', icon: 'sparkles' },
  { id: 'chat', label: 'Chat AI', icon: 'message-square' },
  { id: 'watchlist', label: 'Watchlist', icon: 'bookmark' },
];

const Nav = {
  build() {
    const isAdmin = State.currentUser && State.currentUser.role === 'admin';
    const items = isAdmin ? [...NAV_ITEMS, { id: 'admin', label: 'Admin', icon: 'settings' }] : NAV_ITEMS;

    const desktop = document.getElementById('nav-desktop');
    desktop.innerHTML = items.map(item => `
      <button onclick="Nav.setPage('${item.id}')" data-nav-id="${item.id}"
        class="flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-wider transition-all cursor-pointer nav-btn">
        <i data-lucide="${item.icon}" class="w-3.5 h-3.5"></i>
        <span>${item.label}</span>
        ${item.id === 'watchlist' ? '<span id="watchlist-badge-desktop" class="hidden ml-1 bg-red-600 text-white text-[9px] px-1.5 rounded-full"></span>' : ''}
      </button>
    `).join('');

    const mobile = document.getElementById('nav-mobile');
    const mobileItems = isAdmin ? [...NAV_ITEMS, { id: 'admin', label: 'Admin', icon: 'settings' }, { id: 'profile', label: 'Profile', icon: 'user' }] : [...NAV_ITEMS, { id: 'profile', label: 'Profile', icon: 'user' }];
    mobile.innerHTML = mobileItems.map(item => `
      <button onclick="Nav.setPage('${item.id}')" data-nav-id="${item.id}"
        class="flex flex-col items-center gap-0.5 px-3 py-1.5 rounded-lg text-[10px] font-bold transition-all cursor-pointer nav-btn-mobile">
        <i data-lucide="${item.icon}" class="w-4 h-4"></i>
        <span>${item.label}</span>
        ${item.id === 'watchlist' ? '<span id="watchlist-badge-mobile" class="hidden text-[8px] text-red-500"></span>' : ''}
      </button>
    `).join('');

    if (window.lucide) lucide.createIcons();
    Nav._refreshActiveStates();
    Nav.updateWatchlistBadge();
  },

  setPage(page) {
    State.currentPage = page;
    document.querySelectorAll('[data-page]').forEach(el => {
      el.classList.toggle('hidden-page', el.getAttribute('data-page') !== page);
    });
    Nav._refreshActiveStates();
    window.scrollTo({ top: 0, behavior: 'smooth' });

    if (page === 'watchlist') Watchlist.render();
    if (page === 'profile') Profile.render();
    if (page === 'admin') Admin.load();
    if (page === 'chat') Chat.render();
    if (page === 'results') Results.renderCurrent();

    if (window.lucide) lucide.createIcons();
  },

  _refreshActiveStates() {
    document.querySelectorAll('.nav-btn').forEach(btn => {
      const active = btn.getAttribute('data-nav-id') === State.currentPage;
      btn.className = `flex items-center gap-1.5 px-4 py-2 rounded-lg text-xs font-bold uppercase tracking-wider transition-all cursor-pointer nav-btn ${
        active ? 'bg-[#E50914] text-white shadow-lg shadow-red-600/20' : 'text-gray-400 hover:text-white hover:bg-white/5'
      }`;
    });
    document.querySelectorAll('.nav-btn-mobile').forEach(btn => {
      const active = btn.getAttribute('data-nav-id') === State.currentPage;
      btn.className = `flex flex-col items-center gap-0.5 px-3 py-1.5 rounded-lg text-[10px] font-bold transition-all cursor-pointer nav-btn-mobile ${
        active ? 'text-[#E50914]' : 'text-gray-500'
      }`;
    });
  },

  updateWatchlistBadge() {
    const count = State.watchlist.length;
    ['watchlist-badge-desktop', 'watchlist-badge-mobile'].forEach(id => {
      const el = document.getElementById(id);
      if (!el) return;
      if (count > 0) {
        el.textContent = String(count);
        el.classList.remove('hidden');
      } else {
        el.classList.add('hidden');
      }
    });
  },
};

/* ---------------------------------------------------------------------- */
/* Movie card rendering (shared across pages)                              */
/* ---------------------------------------------------------------------- */

function renderStars(rating) {
  return `<i data-lucide="star" class="w-3.5 h-3.5 text-yellow-400 fill-yellow-400"></i><span class="text-xs font-bold text-yellow-400">${rating}</span>`;
}

function movieCardHTML(movie) {
  const isFav = State.favorites.some(m => m.id === movie.id);
  const matchBadge = movie.matchPercentage
    ? `<div class="absolute top-2 left-2 bg-black/70 backdrop-blur px-2 py-1 rounded-lg text-[10px] font-black text-cyan-400 border border-cyan-400/30">${movie.matchPercentage}% MATCH</div>`
    : '';
  const langBadge = movie.language && movie.language !== 'English'
    ? `<div class="absolute bottom-2 right-2 bg-[#6C63FF]/90 backdrop-blur px-1.5 py-0.5 rounded text-[9px] font-bold text-white">${escapeHtml(movie.language)}</div>`
    : '';
  return `
    <div class="group relative bg-[#111625] border border-white/5 rounded-2xl overflow-hidden hover:border-red-600/50 transition-all cursor-pointer hover:-translate-y-1 duration-300"
         onclick="Modal.open('${movie.id}')" data-movie-id="${movie.id}">
      <div class="aspect-[2/3] relative overflow-hidden bg-gray-900">
        <img src="${movie.posterUrl}" alt="${escapeHtml(movie.title)}" loading="lazy"
             class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500" />
        ${matchBadge}
        ${langBadge}
        <button onclick="event.stopPropagation(); Modal.toggleFavorite('${movie.id}')"
          class="absolute top-2 right-2 p-1.5 rounded-full bg-black/60 backdrop-blur hover:bg-black/80 transition">
          <i data-lucide="heart" class="w-3.5 h-3.5 ${isFav ? 'text-red-500 fill-red-500' : 'text-white'}"></i>
        </button>
        <div class="absolute inset-x-0 bottom-0 h-16 bg-gradient-to-t from-black/90 to-transparent"></div>
      </div>
      <div class="p-3 space-y-1.5">
        <h4 class="text-sm font-bold text-white line-clamp-1">${escapeHtml(movie.title)}</h4>
        <div class="flex items-center justify-between text-[11px] text-gray-500">
          <span>${movie.year}</span>
          <span class="flex items-center gap-1">${renderStars(movie.rating)}</span>
        </div>
        <div class="flex flex-wrap gap-1 pt-0.5">
          ${(movie.genres || []).slice(0, 2).map(g => `<span class="text-[9px] bg-white/5 text-gray-400 px-1.5 py-0.5 rounded">${escapeHtml(g)}</span>`).join('')}
        </div>
      </div>
    </div>
  `;
}

function escapeHtml(str) {
  if (str === null || str === undefined) return '';
  return String(str).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
}

// Some catalog entries don't have a verified YouTube trailer ID attached
// (rather than guess and risk an embed pointing at the wrong video, we
// link out to a YouTube search for the title instead).
function trailerButtonHTML(movie, size = 'sm') {
  const padding = size === 'lg' ? 'px-5 py-3 text-sm' : 'px-4 py-2.5 text-xs';
  if (movie.trailerUrl) {
    return `
      <button onclick="Player.playTrailer('${movie.trailerUrl}')" class="flex items-center gap-2 ${padding} bg-[#E50914] hover:bg-red-700 text-white font-bold rounded-xl">
        <i data-lucide="play" class="w-4 h-4"></i> Watch Trailer
      </button>
    `;
  }
  const query = encodeURIComponent(`${movie.title} ${movie.year || ''} official trailer`);
  return `
    <a href="https://www.youtube.com/results?search_query=${query}" target="_blank" rel="noopener noreferrer"
      class="flex items-center gap-2 ${padding} bg-white/10 hover:bg-white/20 border border-white/10 text-white font-bold rounded-xl">
      <i data-lucide="search" class="w-4 h-4"></i> Find Trailer
    </a>
  `;
}

/* ---------------------------------------------------------------------- */
/* Catalog / Home page                                                     */
/* ---------------------------------------------------------------------- */

const Catalog = {
  languageFilter: 'all',
  visibleCount: 24,
  pageSize: 24,

  async load() {
    try {
      State.movies = await api('/api/movies');
      Catalog._applyFilters();
    } catch (e) {
      toast('Failed to load catalog: ' + e.message, 'error');
    }
  },

  _applyFilters() {
    const q = State.searchQuery.trim().toLowerCase();
    State.filteredMovies = State.movies.filter(m => {
      const matchesQuery = !q ||
        m.title.toLowerCase().includes(q) ||
        (m.genres || []).some(g => g.toLowerCase().includes(q)) ||
        (m.director || '').toLowerCase().includes(q) ||
        (m.language || '').toLowerCase().includes(q);
      const matchesLang = Catalog.languageFilter === 'all' || m.language === Catalog.languageFilter;
      return matchesQuery && matchesLang;
    });
    Catalog.visibleCount = Catalog.pageSize;
    Catalog.renderGrid();
    Catalog._renderLanguageChips();
  },

  renderGrid() {
    const grid = document.getElementById('movie-grid');
    if (!grid) return;
    if (State.filteredMovies.length === 0) {
      grid.innerHTML = `<div class="col-span-full text-center py-10 text-gray-500 text-sm">No movies matched your search. Try another title, genre, or language.</div>`;
    } else {
      const visible = State.filteredMovies.slice(0, Catalog.visibleCount);
      grid.innerHTML = visible.map(movieCardHTML).join('');
    }
    const loadMoreBtn = document.getElementById('movie-grid-load-more');
    if (loadMoreBtn) {
      const hasMore = State.filteredMovies.length > Catalog.visibleCount;
      loadMoreBtn.classList.toggle('hidden', !hasMore);
      if (hasMore) {
        loadMoreBtn.textContent = `Show More Movies (${State.filteredMovies.length - Catalog.visibleCount} left)`;
      }
    }
    if (window.lucide) lucide.createIcons();
  },

  loadMore() {
    Catalog.visibleCount += Catalog.pageSize;
    Catalog.renderGrid();
  },

  setLanguageFilter(lang) {
    Catalog.languageFilter = lang;
    Catalog._applyFilters();
  },

  _renderLanguageChips() {
    document.querySelectorAll('.lang-filter-chip').forEach(chip => {
      const active = chip.getAttribute('data-lang-filter') === Catalog.languageFilter;
      chip.className = `lang-filter-chip text-xs px-3 py-1.5 rounded-full border transition ${
        active ? 'bg-[#6C63FF] border-[#6C63FF] text-white' : 'bg-white/5 border-white/10 text-gray-400 hover:border-white/30'
      }`;
    });
  },

  onSearch(value) {
    State.searchQuery = value;
    const clearBtn = document.getElementById('search-clear-btn');
    clearBtn.classList.toggle('hidden', !value);
    Catalog._applyFilters();
  },

  clearSearch() {
    document.getElementById('search-input').value = '';
    Catalog.onSearch('');
  },

  searchGenre(genre) {
    document.getElementById('search-input').value = genre;
    Catalog.onSearch(genre);
    document.getElementById('trending-section').scrollIntoView({ behavior: 'smooth' });
  },
};

/* ---------------------------------------------------------------------- */
/* Movie detail modal + favorites/watchlist toggles                       */
/* ---------------------------------------------------------------------- */

const Modal = {
  open(movieId) {
    const movie = Modal._findMovie(movieId);
    if (!movie) return;
    State.activeMovieDetail = movie;

    const isFav = State.favorites.some(m => m.id === movie.id);
    const isWatch = State.watchlist.some(m => m.id === movie.id);

    const existing = document.getElementById('movie-detail-modal');
    if (existing) existing.remove();

    const wrapper = document.createElement('div');
    wrapper.id = 'movie-detail-modal';
    wrapper.className = 'fixed inset-0 z-50 bg-[#0B0F19]/95 backdrop-blur-md flex items-center justify-center p-4';
    wrapper.onclick = (e) => { if (e.target === wrapper) Modal.close(); };
    wrapper.innerHTML = `
      <div class="w-full max-w-3xl bg-[#0f1424] border border-white/10 rounded-2xl overflow-hidden shadow-2xl max-h-[90vh] overflow-y-auto">
        <div class="relative h-56 md:h-72">
          <img src="${movie.backdropUrl || movie.posterUrl}" class="w-full h-full object-cover" alt="${escapeHtml(movie.title)}" />
          <div class="absolute inset-0 bg-gradient-to-t from-[#0f1424] via-[#0f1424]/40 to-transparent"></div>
          <button onclick="Modal.close()" class="absolute top-4 right-4 px-3 py-1.5 bg-black/60 hover:bg-black/80 text-white text-xs font-bold rounded-lg">CLOSE [X]</button>
          <div class="absolute bottom-4 left-6 right-6">
            <h2 class="text-2xl md:text-3xl font-black text-white text-glow">${escapeHtml(movie.title)}</h2>
            <div class="flex items-center gap-3 mt-1 text-xs text-gray-300">
              <span>${movie.year}</span><span>•</span><span>${movie.runtime}</span><span>•</span>${renderStars(movie.rating)}
              ${movie.matchPercentage ? `<span class="ml-2 text-cyan-400 font-bold">${movie.matchPercentage}% MATCH</span>` : ''}
            </div>
          </div>
        </div>
        <div class="p-6 space-y-4">
          ${movie.explanation ? `<div class="p-3 rounded-xl bg-cyan-400/5 border border-cyan-400/15 text-xs text-cyan-300 flex gap-2"><i data-lucide="bot" class="w-4 h-4 flex-shrink-0 mt-0.5"></i><span>${escapeHtml(movie.explanation)}</span></div>` : ''}
          <div class="flex flex-wrap gap-1.5">${(movie.genres || []).map(g => `<span class="text-[10px] bg-white/5 text-gray-300 px-2 py-1 rounded-full border border-white/10">${escapeHtml(g)}</span>`).join('')}</div>
          <p class="text-sm text-gray-300 leading-relaxed">${escapeHtml(movie.fullSynopsis || movie.description || '')}</p>
          <div class="text-xs text-gray-400 space-y-1">
            <div><span class="text-gray-500 font-bold">Director:</span> ${escapeHtml(movie.director || 'Unknown')}</div>
            <div><span class="text-gray-500 font-bold">Cast:</span> ${(movie.cast || []).map(escapeHtml).join(', ')}</div>
          </div>
          <div class="flex flex-wrap gap-3 pt-2">
            ${trailerButtonHTML(movie, 'sm')}
            <button onclick="Modal.toggleWatchlist('${movie.id}')" id="modal-watchlist-btn" class="flex items-center gap-2 px-4 py-2.5 bg-white/10 hover:bg-white/20 border border-white/10 text-white font-bold rounded-xl text-xs">
              <i data-lucide="bookmark" class="w-4 h-4 ${isWatch ? 'fill-white' : ''}"></i> ${isWatch ? 'In Watchlist' : 'Add to Watchlist'}
            </button>
            <button onclick="Modal.toggleFavorite('${movie.id}')" id="modal-favorite-btn" class="flex items-center gap-2 px-4 py-2.5 bg-white/10 hover:bg-white/20 border border-white/10 text-white font-bold rounded-xl text-xs">
              <i data-lucide="heart" class="w-4 h-4 ${isFav ? 'text-red-500 fill-red-500' : ''}"></i> ${isFav ? 'Favorited' : 'Add Favorite'}
            </button>
          </div>
        </div>
      </div>
    `;
    document.body.appendChild(wrapper);
    if (window.lucide) lucide.createIcons();
  },

  close() {
    const existing = document.getElementById('movie-detail-modal');
    if (existing) existing.remove();
    State.activeMovieDetail = null;
  },

  _findMovie(movieId) {
    return State.movies.find(m => m.id === movieId) ||
      State.recommendations.find(m => m.id === movieId) ||
      State.watchlist.find(m => m.id === movieId) ||
      State.favorites.find(m => m.id === movieId) ||
      (State.activeMovieDetail && State.activeMovieDetail.id === movieId ? State.activeMovieDetail : null);
  },

  toggleFavorite(movieId) {
    const movie = Modal._findMovie(movieId);
    if (!movie) return;
    const idx = State.favorites.findIndex(m => m.id === movieId);
    if (idx >= 0) {
      State.favorites.splice(idx, 1);
      toast('Removed from favorites');
    } else {
      State.favorites.push(movie);
      toast('Added to favorites ❤️');
      logAction('favorite', `Marked "${movie.title}" as a favorite.`);
    }
    persist('favorites', State.favorites);
    Catalog.renderGrid();
    Results.renderCurrent();
    if (State.currentPage === 'watchlist') Watchlist.render();
    const btn = document.getElementById('modal-favorite-btn');
    if (btn) Modal.open(movieId);
  },

  toggleWatchlist(movieId) {
    const movie = Modal._findMovie(movieId);
    if (!movie) return;
    const idx = State.watchlist.findIndex(m => m.id === movieId);
    if (idx >= 0) {
      State.watchlist.splice(idx, 1);
      toast('Removed from watchlist');
    } else {
      State.watchlist.push(movie);
      toast('Added to watchlist 🔖');
      logAction('watchlist', `Added "${movie.title}" to watchlist.`);
    }
    persist('watchlist', State.watchlist);
    Nav.updateWatchlistBadge();
    if (State.currentPage === 'watchlist') Watchlist.render();
    const btn = document.getElementById('modal-watchlist-btn');
    if (btn) Modal.open(movieId);
  },
};

/* ---------------------------------------------------------------------- */
/* Trailer player                                                          */
/* ---------------------------------------------------------------------- */

const Player = {
  playTrailer(youtubeId) {
    const modal = document.getElementById('trailer-modal');
    const iframe = document.getElementById('trailer-iframe');
    iframe.src = `https://www.youtube.com/embed/${youtubeId}?autoplay=1`;
    modal.classList.remove('hidden');
    modal.classList.add('flex');
  },
  closeTrailer(evt) {
    if (evt && evt.target && evt.target.id !== 'trailer-modal' && !evt.currentTarget) return;
    const modal = document.getElementById('trailer-modal');
    const iframe = document.getElementById('trailer-iframe');
    iframe.src = '';
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  },
};

/* ---------------------------------------------------------------------- */
/* Quiz                                                                     */
/* ---------------------------------------------------------------------- */

const QUIZ_TIPS = [
  "I'm analyzing your mood to filter tonal matches - happy people love comedies, curious minds crave mysteries!",
  'Who you watch with matters! Family picks skew toward Animation, while date nights favor Romance & Drama.',
  'Genres are the backbone of my matching algorithm - the more you pick, the more precise I get.',
  "Runtime matters. I'll strictly filter out movies that don't fit your available time window tonight.",
  'The experience you want tells me the emotional payoff to prioritize in my final ranking.',
  'Special preferences like "Plot Twists" or "Hidden Gems" apply a powerful bonus-scoring multiplier!',
];

const Quiz = {
  start() {
    State.quizStep = 0;
    State.quizAnswers = {};
    Nav.setPage('quiz');
    Quiz.render();
  },

  render() {
    const q = window.QUESTIONS[State.quizStep];
    const total = window.QUESTIONS.length;
    const pct = Math.round(((State.quizStep + 1) / total) * 100);

    document.getElementById('quiz-progress-bar').style.width = pct + '%';
    document.getElementById('quiz-progress-label').textContent = `Question ${String(State.quizStep + 1).padStart(2, '0')} of ${String(total).padStart(2, '0')}`;
    document.getElementById('quiz-progress-percent').textContent = `${pct}% COMPLETE`;
    document.getElementById('quiz-question-title').textContent = q.title;
    document.getElementById('quiz-tip').textContent = QUIZ_TIPS[State.quizStep] || QUIZ_TIPS[0];

    const grid = document.getElementById('quiz-options-grid');
    const selected = State.quizAnswers[q.id];
    grid.innerHTML = q.options.map((opt, idx) => {
      const isSelected = q.type === 'multi'
        ? (Array.isArray(selected) && selected.includes(opt))
        : selected === opt;
      return `
        <button type="button" data-option-idx="${idx}"
          class="quiz-option-btn p-4 rounded-xl border text-sm font-semibold transition-all text-left cursor-pointer ${
            isSelected ? 'bg-[#E50914]/15 border-[#E50914] text-white' : 'bg-white/5 border-white/10 text-gray-300 hover:border-white/30'
          }">
          ${escapeHtml(opt)}
        </button>
      `;
    }).join('');

    // NOTE: option text is bound via data-option-idx + addEventListener
    // (not an inline onclick="...") so that option labels can safely
    // contain quotes, apostrophes, or any other character without
    // corrupting the generated HTML.
    grid.querySelectorAll('.quiz-option-btn').forEach((btn) => {
      btn.addEventListener('click', () => {
        const optionIdx = parseInt(btn.getAttribute('data-option-idx'), 10);
        Quiz.selectOption(q.id, q.options[optionIdx], q.type);
      });
    });

    const prevBtn = document.getElementById('quiz-prev-btn');
    prevBtn.disabled = State.quizStep === 0;
    prevBtn.className = `flex-1 py-3.5 rounded-xl border font-bold text-sm transition-all flex items-center justify-center gap-2 ${
      State.quizStep === 0 ? 'border-white/5 text-gray-600 cursor-not-allowed bg-transparent' : 'border-white/20 text-white hover:bg-white/10 cursor-pointer'
    }`;

    const isLast = State.quizStep === total - 1;
    document.getElementById('quiz-next-btn').classList.toggle('hidden', isLast);
    document.getElementById('quiz-submit-btn').classList.toggle('hidden', !isLast);

    const canProceed = q.type === 'multi' ? (Array.isArray(selected) && selected.length > 0) : !!selected;
    document.getElementById('quiz-next-btn').disabled = !canProceed;
    document.getElementById('quiz-submit-btn').disabled = !canProceed;

    if (window.lucide) lucide.createIcons();
  },

  selectOption(questionId, option, type) {
    if (type === 'multi') {
      const current = Array.isArray(State.quizAnswers[questionId]) ? [...State.quizAnswers[questionId]] : [];
      const idx = current.indexOf(option);
      if (idx >= 0) current.splice(idx, 1); else current.push(option);
      State.quizAnswers[questionId] = current;
    } else {
      State.quizAnswers[questionId] = option;
    }
    Quiz.render();
  },

  prev() {
    if (State.quizStep > 0) { State.quizStep -= 1; Quiz.render(); }
  },

  next() {
    if (State.quizStep < window.QUESTIONS.length - 1) { State.quizStep += 1; Quiz.render(); }
  },

  submit() {
    Nav.setPage('results');
    Results.generate(State.quizAnswers);
  },
};

/* ---------------------------------------------------------------------- */
/* Results                                                                  */
/* ---------------------------------------------------------------------- */

const Results = {
  async generate(answers) {
    State.resultsLoading = true;
    State.recommendations = [];
    document.getElementById('results-loading').classList.remove('hidden');
    document.getElementById('results-loading').classList.add('flex');
    document.getElementById('results-empty').classList.add('hidden');
    document.getElementById('results-content').classList.add('hidden');
    document.getElementById('results-loading-mood').textContent = `Mood: ${answers.mood || 'Any'}`;
    document.getElementById('results-loading-experience').textContent = `Experience: ${answers.experience || 'Any'}`;

    try {
      const recs = await api('/api/movies/recommend', {
        method: 'POST',
        body: JSON.stringify({ answers, username: State.currentUser ? State.currentUser.username : 'Guest' }),
      });
      State.recommendations = recs;
      State.history.unshift({
        date: new Date().toISOString(),
        mood: answers.mood,
        experience: answers.experience,
        topPick: recs[0] ? recs[0].title : 'N/A',
        count: recs.length,
      });
      State.history = State.history.slice(0, 15);
      persist('history', State.history);
    } catch (e) {
      toast('Recommendation engine error: ' + e.message, 'error');
    } finally {
      State.resultsLoading = false;
      Results.renderCurrent();
    }
  },

  renderCurrent() {
    if (State.currentPage !== 'results') return;
    const loadingEl = document.getElementById('results-loading');
    const emptyEl = document.getElementById('results-empty');
    const contentEl = document.getElementById('results-content');

    if (State.resultsLoading) {
      loadingEl.classList.remove('hidden'); loadingEl.classList.add('flex');
      emptyEl.classList.add('hidden'); contentEl.classList.add('hidden');
      return;
    }
    loadingEl.classList.add('hidden'); loadingEl.classList.remove('flex');

    if (!State.recommendations || State.recommendations.length === 0) {
      emptyEl.classList.remove('hidden'); emptyEl.classList.add('flex');
      contentEl.classList.add('hidden');
      if (window.lucide) lucide.createIcons();
      return;
    }
    emptyEl.classList.add('hidden');
    contentEl.classList.remove('hidden');

    const [top, ...rest] = State.recommendations;
    document.getElementById('results-hero').innerHTML = Results._heroCard(top);
    document.getElementById('results-alternates').innerHTML = rest.map(movieCardHTML).join('');
    if (window.lucide) lucide.createIcons();
  },

  _heroCard(movie) {
    const isFav = State.favorites.some(m => m.id === movie.id);
    const isWatch = State.watchlist.some(m => m.id === movie.id);
    return `
      <div class="relative rounded-3xl overflow-hidden border border-white/10 bg-[#0f1424]">
        <div class="relative h-64 md:h-96">
          <img src="${movie.backdropUrl || movie.posterUrl}" class="w-full h-full object-cover" alt="${escapeHtml(movie.title)}" />
          <div class="absolute inset-0 bg-gradient-to-t from-[#0f1424] via-[#0f1424]/50 to-transparent"></div>
          <div class="absolute top-4 left-4 bg-cyan-400/90 text-black text-xs font-black px-3 py-1.5 rounded-full">
            🏆 TOP PICK - ${movie.matchPercentage}% MATCH
          </div>
        </div>
        <div class="p-6 md:p-8 space-y-4 -mt-16 relative z-10">
          <h2 class="text-2xl md:text-4xl font-black text-glow">${escapeHtml(movie.title)}</h2>
          <div class="flex items-center gap-3 text-sm text-gray-300">
            <span>${movie.year}</span><span>•</span><span>${movie.runtime}</span><span>•</span>${renderStars(movie.rating)}
          </div>
          <div class="flex flex-wrap gap-1.5">${(movie.genres || []).map(g => `<span class="text-[10px] bg-white/5 text-gray-300 px-2 py-1 rounded-full border border-white/10">${escapeHtml(g)}</span>`).join('')}</div>
          <div class="p-3 rounded-xl bg-cyan-400/5 border border-cyan-400/15 text-xs text-cyan-300 flex gap-2">
            <i data-lucide="bot" class="w-4 h-4 flex-shrink-0 mt-0.5"></i><span>${escapeHtml(movie.explanation || '')}</span>
          </div>
          <p class="text-sm text-gray-300 leading-relaxed">${escapeHtml(movie.fullSynopsis || movie.description || '')}</p>
          <div class="flex flex-wrap gap-3 pt-2">
            ${trailerButtonHTML(movie, 'lg')}
            <button onclick="Modal.toggleWatchlist('${movie.id}')" class="flex items-center gap-2 px-5 py-3 bg-white/10 hover:bg-white/20 border border-white/10 text-white font-bold rounded-xl text-sm">
              <i data-lucide="bookmark" class="w-4 h-4 ${isWatch ? 'fill-white' : ''}"></i> ${isWatch ? 'In Watchlist' : 'Add to Watchlist'}
            </button>
            <button onclick="Modal.toggleFavorite('${movie.id}')" class="flex items-center gap-2 px-5 py-3 bg-white/10 hover:bg-white/20 border border-white/10 text-white font-bold rounded-xl text-sm">
              <i data-lucide="heart" class="w-4 h-4 ${isFav ? 'text-red-500 fill-red-500' : ''}"></i> ${isFav ? 'Favorited' : 'Add Favorite'}
            </button>
          </div>
        </div>
      </div>
    `;
  },
};

/* ---------------------------------------------------------------------- */
/* Chat assistant                                                           */
/* ---------------------------------------------------------------------- */

const Chat = {
  render() {
    const box = document.getElementById('chat-messages');
    if (State.chatMessages.length === 0) {
      box.innerHTML = `
        <div class="flex flex-col items-start">
          <div class="max-w-[85%] bg-white/5 border border-white/10 rounded-2xl rounded-tl-sm px-4 py-3 text-sm text-gray-200">
            👋 Hi! I'm your MovieMate AI companion. Ask me for recommendations by mood, genre, cast, or similar titles!
          </div>
        </div>
      `;
      if (window.lucide) lucide.createIcons();
      return;
    }
    box.innerHTML = State.chatMessages.map(msg => `
      <div class="flex flex-col ${msg.sender === 'user' ? 'items-end' : 'items-start'}">
        <div class="max-w-[85%] ${msg.sender === 'user' ? 'bg-[#E50914] text-white rounded-tr-sm' : 'bg-white/5 border border-white/10 text-gray-200 rounded-tl-sm'} rounded-2xl px-4 py-3 text-sm whitespace-pre-wrap">${Chat._markdownLite(msg.text)}</div>
        ${msg.movies && msg.movies.length ? `<div class="grid grid-cols-2 sm:grid-cols-3 gap-3 mt-2 max-w-[95%]">${msg.movies.map(movieCardHTML).join('')}</div>` : ''}
      </div>
    `).join('');
    box.scrollTop = box.scrollHeight;
    if (window.lucide) lucide.createIcons();
  },

  _markdownLite(text) {
    return escapeHtml(text || '').replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>').replace(/\n/g, '<br/>');
  },

  async send(presetText) {
    const input = document.getElementById('chat-input');
    const text = (typeof presetText === 'string' ? presetText : input.value).trim();
    if (!text) return;
    input.value = '';

    State.chatMessages.push({ id: 'u_' + Date.now(), sender: 'user', text });
    persist('chat', State.chatMessages);
    Chat.render();

    const sendBtn = document.getElementById('chat-send-btn');
    sendBtn.disabled = true;

    State.chatMessages.push({ id: 'thinking', sender: 'ai', text: 'Thinking through the cinema archives...' });
    Chat.render();

    try {
      const data = await api('/api/chat', {
        method: 'POST',
        body: JSON.stringify({ messages: State.chatMessages.filter(m => m.id !== 'thinking').map(m => ({ sender: m.sender, text: m.text })) }),
      });
      State.chatMessages = State.chatMessages.filter(m => m.id !== 'thinking');
      State.chatMessages.push({ id: 'a_' + Date.now(), sender: 'ai', text: data.text, movies: data.movies || [] });
    } catch (e) {
      State.chatMessages = State.chatMessages.filter(m => m.id !== 'thinking');
      State.chatMessages.push({ id: 'a_' + Date.now(), sender: 'ai', text: 'Sorry, I hit a snag reaching the recommendation engine. Please try again.' });
    } finally {
      persist('chat', State.chatMessages);
      Chat.render();
      sendBtn.disabled = false;
    }
  },

  reset() {
    State.chatMessages = [];
    persist('chat', State.chatMessages);
    Chat.render();
  },
};

/* ---------------------------------------------------------------------- */
/* Watchlist page                                                           */
/* ---------------------------------------------------------------------- */

const Watchlist = {
  render() {
    const grid = document.getElementById('watchlist-grid');
    const empty = document.getElementById('watchlist-empty');
    if (State.watchlist.length === 0) {
      grid.classList.add('hidden'); grid.classList.remove('grid');
      empty.classList.remove('hidden'); empty.classList.add('flex');
    } else {
      empty.classList.add('hidden'); empty.classList.remove('flex');
      grid.classList.remove('hidden'); grid.classList.add('grid');
      grid.innerHTML = State.watchlist.map(m => `
        <div class="flex gap-4 bg-white/5 border border-white/10 rounded-2xl p-3 items-center">
          <img src="${m.posterUrl}" class="w-16 h-24 object-cover rounded-lg flex-shrink-0" alt="${escapeHtml(m.title)}" />
          <div class="flex-1 min-w-0">
            <h4 class="font-bold text-sm text-white truncate">${escapeHtml(m.title)}</h4>
            <p class="text-xs text-gray-500">${m.year} • ${m.runtime}</p>
            <div class="flex gap-2 mt-2">
              <button onclick="Modal.open('${m.id}')" class="text-[11px] px-2.5 py-1 bg-white/10 hover:bg-white/20 rounded-lg text-white font-bold">Details</button>
              <button onclick="Modal.toggleWatchlist('${m.id}')" class="text-[11px] px-2.5 py-1 bg-red-600/20 hover:bg-red-600/40 text-red-400 rounded-lg font-bold">Remove</button>
            </div>
          </div>
        </div>
      `).join('');
    }

    const favList = document.getElementById('favorites-list');
    const favEmpty = document.getElementById('favorites-empty');
    if (State.favorites.length === 0) {
      favEmpty.classList.remove('hidden');
      favList.innerHTML = '';
    } else {
      favEmpty.classList.add('hidden');
      favList.innerHTML = State.favorites.map(m => `
        <div onclick="Modal.open('${m.id}')" class="w-24 cursor-pointer group">
          <img src="${m.posterUrl}" class="w-24 h-36 object-cover rounded-xl border border-white/10 group-hover:border-red-600/50 transition" alt="${escapeHtml(m.title)}" />
          <p class="text-[11px] text-gray-400 mt-1 truncate">${escapeHtml(m.title)}</p>
        </div>
      `).join('');
    }
    if (window.lucide) lucide.createIcons();
  },
};

/* ---------------------------------------------------------------------- */
/* Profile page                                                             */
/* ---------------------------------------------------------------------- */

const Profile = {
  render() {
    const u = State.currentUser;
    if (!u) return;
    const initials = u.name ? u.name.split(' ').map(p => p[0]).join('').slice(0, 2).toUpperCase() : u.username.slice(0, 2).toUpperCase();
    document.getElementById('profile-avatar').textContent = initials;
    document.getElementById('header-user-initials').textContent = initials;
    document.getElementById('header-user-name').textContent = u.name || u.username;
    document.getElementById('profile-name').textContent = u.name || u.username;
    document.getElementById('profile-email').textContent = u.email || '—';

    const genreCounts = {};
    State.favorites.concat(State.watchlist).forEach(m => (m.genres || []).forEach(g => { genreCounts[g] = (genreCounts[g] || 0) + 1; }));
    const topGenres = Object.entries(genreCounts).sort((a, b) => b[1] - a[1]).slice(0, 6).map(([g]) => g);
    const genresBox = document.getElementById('profile-genres');
    genresBox.innerHTML = topGenres.length
      ? topGenres.map(g => `<span class="text-[10px] bg-white/5 text-gray-300 px-2 py-1 rounded-full border border-white/10">${escapeHtml(g)}</span>`).join('')
      : `<span class="text-xs text-gray-500">No favorites yet - explore movies to build your taste profile!</span>`;

    const historyBox = document.getElementById('profile-history');
    const historyEmpty = document.getElementById('profile-history-empty');
    if (State.history.length === 0) {
      historyEmpty.classList.remove('hidden');
      historyBox.innerHTML = '';
    } else {
      historyEmpty.classList.add('hidden');
      historyBox.innerHTML = State.history.map(h => `
        <div class="p-3.5 bg-gray-950 border border-white/5 rounded-xl flex items-center justify-between text-xs">
          <div>
            <span class="text-white font-bold block">${escapeHtml(h.topPick)}</span>
            <span class="text-gray-500">Mood: ${escapeHtml(h.mood || '—')} • Experience: ${escapeHtml(h.experience || '—')}</span>
          </div>
          <span class="text-gray-600 font-mono">${new Date(h.date).toLocaleDateString()}</span>
        </div>
      `).join('');
    }
    if (window.lucide) lucide.createIcons();
  },
};

/* ---------------------------------------------------------------------- */
/* Admin dashboard                                                           */
/* ---------------------------------------------------------------------- */

const ADMIN_GENRE_OPTIONS = ['Action', 'Adventure', 'Comedy', 'Drama', 'Romance', 'Thriller', 'Horror', 'Sci-Fi', 'Mystery', 'Fantasy', 'Animation', 'Crime'];
let adminSelectedGenres = [];
let genreChartInstance = null;
let moodChartInstance = null;

const Admin = {
  async load() {
    if (!State.currentUser || State.currentUser.role !== 'admin') { Nav.setPage('home'); return; }
    Admin._renderGenrePicker();
    try {
      const [analytics, actions, recs, movies] = await Promise.all([
        api('/api/analytics'),
        api('/api/admin/actions'),
        api('/api/admin/recommendations'),
        api('/api/movies'),
      ]);
      Admin._renderStats(analytics, movies.length);
      Admin._renderCharts(analytics);
      Admin._renderCatalog(movies);
      Admin._renderActionsLog(actions);
      Admin._renderRecsLog(recs);
    } catch (e) {
      toast('Failed to load admin dashboard: ' + e.message, 'error');
    }
  },

  _renderStats(analytics, movieCount) {
    document.getElementById('admin-stat-total').textContent = analytics.totalRecommendations;
    document.getElementById('admin-stat-users').textContent = analytics.userCount;
    document.getElementById('admin-stat-movies').textContent = movieCount;
    document.getElementById('admin-stat-recent').textContent = analytics.recentRequestsCount;
  },

  _renderCharts(analytics) {
    const genreCtx = document.getElementById('genre-chart');
    const moodCtx = document.getElementById('mood-chart');
    if (genreChartInstance) genreChartInstance.destroy();
    if (moodChartInstance) moodChartInstance.destroy();

    genreChartInstance = new Chart(genreCtx, {
      type: 'bar',
      data: {
        labels: analytics.popularGenres.map(g => g.name),
        datasets: [{ data: analytics.popularGenres.map(g => g.count), backgroundColor: '#E50914', borderRadius: 6 }],
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: '#9ca3af', font: { size: 10 } }, grid: { display: false } },
          y: { ticks: { color: '#9ca3af' }, grid: { color: 'rgba(255,255,255,0.05)' } },
        },
      },
    });

    moodChartInstance = new Chart(moodCtx, {
      type: 'bar',
      data: {
        labels: analytics.moodStats.map(g => g.name),
        datasets: [{ data: analytics.moodStats.map(g => g.count), backgroundColor: '#6C63FF', borderRadius: 6 }],
      },
      options: {
        responsive: true, maintainAspectRatio: false,
        plugins: { legend: { display: false } },
        scales: {
          x: { ticks: { color: '#9ca3af', font: { size: 10 } }, grid: { display: false } },
          y: { ticks: { color: '#9ca3af' }, grid: { color: 'rgba(255,255,255,0.05)' } },
        },
      },
    });
  },

  _renderCatalog(movies) {
    document.getElementById('admin-catalog-count').textContent = movies.length;
    document.getElementById('admin-catalog-list').innerHTML = movies.map(m => `
      <div class="flex items-center gap-3 bg-gray-950 border border-white/5 rounded-xl p-2.5">
        <img src="${m.posterUrl}" class="w-10 h-14 object-cover rounded-lg flex-shrink-0" alt="${escapeHtml(m.title)}" />
        <div class="flex-1 min-w-0">
          <p class="text-xs font-bold text-white truncate">${escapeHtml(m.title)}</p>
          <p class="text-[10px] text-gray-500">${m.year} • ${(m.genres || []).join(', ')} • ${m.createdBy === 'admin' ? 'Custom' : 'System'}</p>
        </div>
        <button onclick="Admin.deleteMovie('${m.id}')" class="p-1.5 text-red-500 hover:bg-red-500/10 rounded-lg flex-shrink-0">
          <i data-lucide="trash-2" class="w-3.5 h-3.5"></i>
        </button>
      </div>
    `).join('');
    if (window.lucide) lucide.createIcons();
  },

  _renderActionsLog(actions) {
    const box = document.getElementById('admin-actions-log');
    if (!actions.length) { box.innerHTML = `<p class="text-gray-600 text-xs">No activity recorded yet.</p>`; return; }
    box.innerHTML = actions.slice(0, 40).map(a => `
      <div class="p-2.5 bg-gray-950 border border-white/5 rounded-lg">
        <div class="flex items-center justify-between">
          <span class="font-bold text-white">${escapeHtml(a.username)}</span>
          <span class="text-gray-600 font-mono text-[10px]">${new Date(a.timestamp).toLocaleTimeString()}</span>
        </div>
        <p class="text-gray-400 mt-0.5">${escapeHtml(a.description)}</p>
      </div>
    `).join('');
  },

  _renderRecsLog(recs) {
    const box = document.getElementById('admin-recs-log');
    if (!recs.length) { box.innerHTML = `<p class="text-gray-600 text-xs">No saved recommendation runs yet.</p>`; return; }
    box.innerHTML = recs.slice(0, 40).map(r => `
      <div class="p-2.5 bg-gray-950 border border-white/5 rounded-lg">
        <div class="flex items-center justify-between">
          <span class="font-bold text-white">${escapeHtml(r.username)}</span>
          <span class="text-gray-600 font-mono text-[10px]">${new Date(r.timestamp).toLocaleTimeString()}</span>
        </div>
        <p class="text-gray-400 mt-0.5">Mood: ${escapeHtml(r.quizAnswers.mood || '—')} → ${r.recommendedMovies.length} movies matched</p>
      </div>
    `).join('');
  },

  _renderGenrePicker() {
    const box = document.getElementById('admin-new-genres');
    box.innerHTML = ADMIN_GENRE_OPTIONS.map(g => `
      <button type="button" onclick="Admin.toggleGenre('${g}')" data-genre="${g}"
        class="text-[10px] px-2 py-1 rounded-full border transition ${adminSelectedGenres.includes(g) ? 'bg-[#E50914] border-[#E50914] text-white' : 'bg-white/5 border-white/10 text-gray-400'}">
        ${g}
      </button>
    `).join('');
  },

  toggleGenre(genre) {
    const idx = adminSelectedGenres.indexOf(genre);
    if (idx >= 0) adminSelectedGenres.splice(idx, 1);
    else if (adminSelectedGenres.length < 3) adminSelectedGenres.push(genre);
    Admin._renderGenrePicker();
  },

  async addMovie(evt) {
    evt.preventDefault();
    if (adminSelectedGenres.length === 0) { toast('Select at least one genre', 'error'); return; }
    const payload = {
      title: document.getElementById('admin-new-title').value.trim(),
      year: parseInt(document.getElementById('admin-new-year').value, 10),
      rating: parseFloat(document.getElementById('admin-new-rating').value),
      genres: adminSelectedGenres,
      runtime: document.getElementById('admin-new-runtime').value.trim(),
      description: document.getElementById('admin-new-description').value.trim(),
      director: document.getElementById('admin-new-director').value.trim(),
    };
    try {
      await api('/api/movies', { method: 'POST', body: JSON.stringify(payload) });
      const successBox = document.getElementById('admin-add-success');
      successBox.textContent = `"${payload.title}" was added to the live catalog!`;
      successBox.classList.remove('hidden');
      setTimeout(() => successBox.classList.add('hidden'), 3000);
      evt.target.reset();
      adminSelectedGenres = [];
      Admin._renderGenrePicker();
      logAction('admin_add_movie', `Admin added new custom movie "${payload.title}" to the catalog.`);
      Admin.load();
      Catalog.load();
    } catch (e) {
      toast('Failed to add movie: ' + e.message, 'error');
    }
  },

  async deleteMovie(movieId) {
    try {
      await api('/api/movies/' + movieId, { method: 'DELETE' });
      toast('Movie removed from catalog');
      logAction('admin_delete_movie', `Admin removed movie ID "${movieId}" from the catalog.`);
      Admin.load();
      Catalog.load();
    } catch (e) {
      toast('Failed to delete movie: ' + e.message, 'error');
    }
  },
};

/* ---------------------------------------------------------------------- */
/* App bootstrap                                                            */
/* ---------------------------------------------------------------------- */

const App = {
  async enterApp() {
    document.getElementById('login-screen-root').classList.add('hidden');
    document.getElementById('moviemate-root').classList.remove('hidden');
    document.getElementById('footer-year').textContent = new Date().getFullYear();

    Nav.build();
    await Catalog.load();
    Nav.setPage('home');
    Chat.render();

    logAction('session', 'Started a new MovieMate session.');
  },

  init() {
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        Modal.close();
        Player.closeTrailer({ currentTarget: true });
      }
    });

    const storedUser = localStorage.getItem('moviemate_user');
    if (storedUser) {
      try {
        State.currentUser = JSON.parse(storedUser);
        loadUserScopedState();
        App.enterApp();
        return;
      } catch (e) { /* fall through to login screen */ }
    }
    if (window.lucide) lucide.createIcons();
  },
};

document.addEventListener('DOMContentLoaded', App.init);
