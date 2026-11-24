/**
 * SALES NEXUS - Intelligent Collapsible Sidebar & Navigation Engine
 * Manages responsive layout, state persistence, menu search, and shortcuts.
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Sidebar Collapse State Management
    const sidebarToggleBtn = document.getElementById('sidebar-toggle-btn');
    const mobileMenuBtn = document.getElementById('mobile-menu-btn');
    const appBody = document.body;

    const savedState = localStorage.getItem('nexus_sidebar_collapsed');
    if (savedState === 'true' && window.innerWidth > 1024) {
        appBody.classList.add('sidebar-collapsed');
    }

    if (sidebarToggleBtn) {
        sidebarToggleBtn.addEventListener('click', () => {
            appBody.classList.toggle('sidebar-collapsed');
            const isCollapsed = appBody.classList.contains('sidebar-collapsed');
            localStorage.setItem('nexus_sidebar_collapsed', isCollapsed);
        });
    }

    if (mobileMenuBtn) {
        mobileMenuBtn.addEventListener('click', () => {
            appBody.classList.toggle('sidebar-mobile-open');
        });
    }

    // 2. In-Menu Real-Time Filter Search
    const menuSearchInput = document.getElementById('sidebar-menu-search');
    if (menuSearchInput) {
        menuSearchInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase().trim();
            const navItems = document.querySelectorAll('.nav-link-custom');
            const categoryHeaders = document.querySelectorAll('.nav-category-header');

            if (!query) {
                navItems.forEach(item => item.style.display = 'flex');
                categoryHeaders.forEach(cat => cat.style.display = 'block');
                return;
            }

            navItems.forEach(item => {
                const text = item.innerText.toLowerCase();
                if (text.includes(query)) {
                    item.style.display = 'flex';
                } else {
                    item.style.display = 'none';
                }
            });

            // Hide empty category headers
            categoryHeaders.forEach(cat => {
                let next = cat.nextElementSibling;
                let hasVisibleChild = false;
                while (next && !next.classList.contains('nav-category-header')) {
                    if (next.style.display !== 'none') {
                        hasVisibleChild = true;
                        break;
                    }
                    next = next.nextElementSibling;
                }
                cat.style.display = hasVisibleChild ? 'block' : 'none';
            });
        });
    }

    // 3. Global Search Modal (Ctrl+K or Cmd+K)
    const searchModal = document.getElementById('global-search-modal');
    const searchModalInput = document.getElementById('global-search-input');
    const searchResultsContainer = document.getElementById('global-search-results');
    const openSearchBtns = document.querySelectorAll('.open-global-search');
    const closeSearchBtn = document.getElementById('close-search-modal');

    function openGlobalSearch() {
        if (searchModal) {
            searchModal.classList.remove('hidden');
            searchModal.classList.add('flex');
            searchModalInput && searchModalInput.focus();
        }
    }

    function closeGlobalSearch() {
        if (searchModal) {
            searchModal.classList.add('hidden');
            searchModal.classList.remove('flex');
        }
    }

    openSearchBtns.forEach(btn => btn.addEventListener('click', openGlobalSearch));
    closeSearchBtn && closeSearchBtn.addEventListener('click', closeGlobalSearch);

    window.addEventListener('keydown', (e) => {
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            if (searchModal && searchModal.classList.contains('hidden')) {
                openGlobalSearch();
            } else {
                closeGlobalSearch();
            }
        }
        if (e.key === 'Escape') {
            closeGlobalSearch();
        }
    });

    // Real-time backend search fetching
    let searchDebounce;
    if (searchModalInput && searchResultsContainer) {
        searchModalInput.addEventListener('input', (e) => {
            clearTimeout(searchDebounce);
            const query = e.target.value.trim();
            if (query.length < 2) {
                searchResultsContainer.innerHTML = '<div class="p-6 text-center text-slate-500 text-sm">Type at least 2 characters to search across pages, transactions, and products...</div>';
                return;
            }

            searchDebounce = setTimeout(() => {
                fetch(`/api/global-search?q=${encodeURIComponent(query)}`)
                    .then(res => res.json())
                    .then(data => {
                        const results = data.results || [];
                        if (results.length === 0) {
                            searchResultsContainer.innerHTML = '<div class="p-6 text-center text-slate-500 text-sm">No matching records found.</div>';
                            return;
                        }

                        let html = '<div class="p-2 space-y-1">';
                        results.forEach(item => {
                            html += `
                                <a href="${item.url}" class="flex items-center justify-between p-3 rounded-lg hover:bg-slate-800/80 transition-colors border border-transparent hover:border-cyan-500/30 text-slate-200">
                                    <div class="flex items-center space-x-3">
                                        <div class="p-2 bg-slate-900 border border-slate-700/60 rounded-md text-cyan-400">
                                            <i data-lucide="${item.icon || 'search'}" class="w-4 h-4"></i>
                                        </div>
                                        <div>
                                            <div class="text-sm font-medium text-white">${item.title}</div>
                                            <div class="text-xs text-slate-400">${item.category}</div>
                                        </div>
                                    </div>
                                    <span class="text-xs text-slate-500 font-mono">Jump →</span>
                                </a>
                            `;
                        });
                        html += '</div>';
                        searchResultsContainer.innerHTML = html;
                        if (window.lucide) window.lucide.createIcons();
                    })
                    .catch(err => {
                        console.error('Search fetch error:', err);
                    });
            }, 250);
        });
    }

    // 4. Initialize Lucide Icons
    if (window.lucide) {
        window.lucide.createIcons();
    }
});
