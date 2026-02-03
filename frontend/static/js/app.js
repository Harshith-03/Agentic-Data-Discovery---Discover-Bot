/**
 * Agentic Data Discovery Bot - Frontend Application
 * Handles UI interactions and API communication
 */

class DataDiscoveryApp {
    constructor() {
        this.baseUrl = '/api';
        this.currentUser = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadDomains();
        this.checkApiStatus();
    }

    bindEvents() {
        // Navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                this.switchView(link.dataset.view);
            });
        });

        // Search
        document.getElementById('searchBtn').addEventListener('click', () => this.performSearch());
        document.getElementById('searchInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') this.performSearch();
        });

        // Example queries
        document.querySelectorAll('.example-query').forEach(btn => {
            btn.addEventListener('click', () => {
                document.getElementById('searchInput').value = btn.dataset.query;
                this.performSearch();
            });
        });

        // User selection
        document.getElementById('userSelect').addEventListener('change', (e) => {
            this.currentUser = e.target.value || null;
        });

        // Catalog filters
        document.getElementById('domainFilter').addEventListener('change', () => this.loadCatalog());
        document.getElementById('priorityFilter').addEventListener('change', () => this.loadCatalog());
        document.getElementById('tableSearch').addEventListener('input', 
            this.debounce(() => this.loadCatalog(), 300)
        );

        // Enrichment button
        document.getElementById('enrichBtn').addEventListener('click', () => this.runEnrichment());

        // Modal close
        document.getElementById('closeModal').addEventListener('click', () => this.closeModal());
        document.getElementById('tableModal').addEventListener('click', (e) => {
            if (e.target.id === 'tableModal') this.closeModal();
        });
    }

    switchView(viewName) {
        // Update nav
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.toggle('active', link.dataset.view === viewName);
        });

        // Update views
        document.querySelectorAll('.view').forEach(view => {
            view.classList.remove('active');
        });
        document.getElementById(`${viewName}View`).classList.add('active');

        // Load data for view
        if (viewName === 'catalog') {
            this.loadCatalog();
        } else if (viewName === 'stats') {
            this.loadStats();
        }
    }

    async checkApiStatus() {
        try {
            const response = await fetch(`${this.baseUrl}/status`);
            const data = await response.json();
            
            if (!data.gemini_configured) {
                console.warn('Gemini API not configured - using mock responses');
            }
        } catch (error) {
            console.error('API status check failed:', error);
        }
    }

    async performSearch() {
        const query = document.getElementById('searchInput').value.trim();
        if (!query) return;

        this.showLoading(true);
        this.hideResults();

        try {
            const response = await fetch(`${this.baseUrl}/discovery/search`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    query: query,
                    user_id: this.currentUser
                })
            });

            const data = await response.json();
            this.displayResults(data);
        } catch (error) {
            console.error('Search failed:', error);
            this.showError('Search failed. Please try again.');
        } finally {
            this.showLoading(false);
        }
    }

    displayResults(data) {
        const resultsSection = document.getElementById('resultsSection');
        const resultsContainer = document.getElementById('resultsContainer');
        const executionTime = document.getElementById('executionTime');
        const confidenceBadge = document.getElementById('confidenceBadge');
        const suggestedApproach = document.getElementById('suggestedApproach');

        // Show section
        resultsSection.classList.remove('hidden');

        // Execution time
        executionTime.textContent = `${data.execution_time_ms}ms`;

        // Confidence badge
        const confidence = data.results?.confidence || 'medium';
        confidenceBadge.textContent = `Confidence: ${confidence.charAt(0).toUpperCase() + confidence.slice(1)}`;
        confidenceBadge.className = `confidence-badge ${confidence}`;

        // Suggested approach
        if (data.results?.suggested_approach) {
            suggestedApproach.innerHTML = `<strong>💡 Approach:</strong> ${data.results.suggested_approach}`;
            suggestedApproach.classList.remove('hidden');
        } else {
            suggestedApproach.classList.add('hidden');
        }

        // Results
        const tables = data.results?.matched_tables || [];
        if (tables.length === 0) {
            resultsContainer.innerHTML = `
                <div class="no-results">
                    <p>No matching tables found. Try rephrasing your query.</p>
                </div>
            `;
            return;
        }

        resultsContainer.innerHTML = tables.map((table, index) => this.renderResultCard(table, index, data.query)).join('');

        // Bind feedback buttons
        resultsContainer.querySelectorAll('.feedback-btn').forEach(btn => {
            btn.addEventListener('click', (e) => this.handleFeedback(e, data.query));
        });

        // Bind table name clicks
        resultsContainer.querySelectorAll('.table-name').forEach(el => {
            el.addEventListener('click', () => {
                this.showTableDetails(el.dataset.schema, el.dataset.table);
            });
        });
    }

    renderResultCard(table, index, query) {
        const fullDetails = table.full_details || {};
        const columns = table.relevant_columns || [];
        const tags = fullDetails.tags || [];

        return `
            <div class="result-card" data-index="${index}">
                <div class="result-card-header">
                    <div class="table-info">
                        <div class="table-name" data-schema="${table.schema}" data-table="${table.table}">
                            <i class="fas fa-table"></i>
                            ${table.schema}.${table.table}
                        </div>
                        <div class="schema-name">${fullDetails.description || 'No description available'}</div>
                    </div>
                    <div class="relevance-score">
                        <i class="fas fa-star"></i>
                        ${Math.round((table.relevance_score || 0.8) * 100)}%
                    </div>
                </div>
                
                <p class="result-reason">${table.reason || ''}</p>
                
                ${columns.length > 0 ? `
                    <div class="relevant-columns">
                        ${columns.slice(0, 6).map(col => `
                            <span class="column-chip" title="${col.usage || col.description || ''}">${col.name}</span>
                        `).join('')}
                        ${columns.length > 6 ? `<span class="column-chip">+${columns.length - 6} more</span>` : ''}
                    </div>
                ` : ''}
                
                <div class="result-tags">
                    ${fullDetails.priority === 'high' ? '<span class="tag priority-high">High Priority</span>' : ''}
                    ${fullDetails.is_pii ? '<span class="tag pii">Contains PII</span>' : ''}
                    ${tags.slice(0, 4).map(tag => `<span class="tag">${tag}</span>`).join('')}
                </div>
                
                <div class="feedback-buttons">
                    <button class="feedback-btn thumbs-up" data-helpful="true" data-table-id="${fullDetails.id || ''}" data-query="${this.escapeHtml(query)}">
                        <i class="fas fa-thumbs-up"></i> Helpful
                    </button>
                    <button class="feedback-btn thumbs-down" data-helpful="false" data-table-id="${fullDetails.id || ''}" data-query="${this.escapeHtml(query)}">
                        <i class="fas fa-thumbs-down"></i> Not Helpful
                    </button>
                </div>
            </div>
        `;
    }

    async handleFeedback(event, query) {
        const btn = event.currentTarget;
        const isHelpful = btn.dataset.helpful === 'true';
        const tableId = btn.dataset.tableId ? parseInt(btn.dataset.tableId) : null;

        // Visual feedback
        const card = btn.closest('.result-card');
        card.querySelectorAll('.feedback-btn').forEach(b => b.classList.remove('active'));
        btn.classList.add('active');

        try {
            await fetch(`${this.baseUrl}/feedback/submit`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    query_text: query,
                    suggested_table_id: tableId,
                    is_helpful: isHelpful,
                    user_id: this.currentUser
                })
            });
        } catch (error) {
            console.error('Feedback submission failed:', error);
        }
    }

    async loadCatalog() {
        const domain = document.getElementById('domainFilter').value;
        const priority = document.getElementById('priorityFilter').value;
        const search = document.getElementById('tableSearch').value;

        const params = new URLSearchParams();
        if (domain) params.append('domain', domain);
        if (priority) params.append('priority', priority);

        try {
            const response = await fetch(`${this.baseUrl}/catalog/tables?${params}`);
            const data = await response.json();

            let tables = data.tables || [];
            
            // Client-side search filter
            if (search) {
                const searchLower = search.toLowerCase();
                tables = tables.filter(t => 
                    t.name.toLowerCase().includes(searchLower) ||
                    (t.description && t.description.toLowerCase().includes(searchLower))
                );
            }

            this.renderCatalog(tables);
        } catch (error) {
            console.error('Failed to load catalog:', error);
        }
    }

    renderCatalog(tables) {
        const container = document.getElementById('catalogContainer');
        
        if (tables.length === 0) {
            container.innerHTML = '<p class="no-results">No tables found matching your filters.</p>';
            return;
        }

        container.innerHTML = tables.map(table => `
            <div class="catalog-card" data-schema="${table.schema}" data-table="${table.name}">
                <div class="catalog-card-header">
                    <div>
                        <div class="catalog-card-title">${table.name}</div>
                        <div class="catalog-card-schema">${table.schema}</div>
                    </div>
                    <span class="priority-badge ${table.priority}">${table.priority}</span>
                </div>
                <p class="catalog-card-desc">${table.description || 'No description'}</p>
                <div class="catalog-card-meta">
                    <span><i class="fas fa-database"></i> ${table.domain}</span>
                    <span><i class="fas fa-search"></i> ${table.query_count || 0} queries</span>
                </div>
            </div>
        `).join('');

        // Bind click events
        container.querySelectorAll('.catalog-card').forEach(card => {
            card.addEventListener('click', () => {
                this.showTableDetails(card.dataset.schema, card.dataset.table);
            });
        });
    }

    async loadDomains() {
        try {
            const response = await fetch(`${this.baseUrl}/catalog/domains`);
            const data = await response.json();

            const select = document.getElementById('domainFilter');
            (data.domains || []).forEach(domain => {
                const option = document.createElement('option');
                option.value = domain.name;
                option.textContent = `${domain.name} (${domain.table_count})`;
                select.appendChild(option);
            });
        } catch (error) {
            console.error('Failed to load domains:', error);
        }
    }

    async loadStats() {
        try {
            // Load catalog stats
            const statsResponse = await fetch(`${this.baseUrl}/catalog/stats`);
            const stats = await statsResponse.json();

            // Update stat cards
            const tablesByDomain = stats.tables_by_domain || {};
            const totalTables = Object.values(tablesByDomain).reduce((a, b) => a + b, 0);
            document.getElementById('totalTables').textContent = totalTables;
            document.getElementById('totalColumns').textContent = stats.total_columns || '-';
            
            const highPriority = stats.tables_by_priority?.high || 0;
            document.getElementById('highPriorityCount').textContent = highPriority;

            // Load feedback stats
            const feedbackResponse = await fetch(`${this.baseUrl}/feedback/stats?days=30`);
            const feedbackStats = await feedbackResponse.json();
            document.getElementById('satisfactionRate').textContent = 
                `${feedbackStats.satisfaction_rate || 0}%`;

            // Render charts
            this.renderTopTablesChart(stats.top_queried_tables || []);
            this.renderDomainChart(tablesByDomain);
            this.renderFeedbackList(feedbackStats.recent_comments || []);

        } catch (error) {
            console.error('Failed to load stats:', error);
        }
    }

    renderTopTablesChart(tables) {
        const container = document.getElementById('topTablesChart');
        if (tables.length === 0) {
            container.innerHTML = '<p class="no-data">No query data available</p>';
            return;
        }

        const maxCount = Math.max(...tables.map(t => t.query_count));

        container.innerHTML = tables.slice(0, 8).map(table => `
            <div class="chart-bar">
                <span class="chart-label" title="${table.name}">${table.name}</span>
                <div class="chart-bar-bg">
                    <div class="chart-bar-fill" style="width: ${(table.query_count / maxCount) * 100}%">
                        ${table.query_count}
                    </div>
                </div>
            </div>
        `).join('');
    }

    renderDomainChart(domains) {
        const container = document.getElementById('domainChart');
        const entries = Object.entries(domains).filter(([_, count]) => count > 0);
        
        if (entries.length === 0) {
            container.innerHTML = '<p class="no-data">No domain data available</p>';
            return;
        }

        const maxCount = Math.max(...entries.map(([_, count]) => count));

        container.innerHTML = entries.map(([domain, count]) => `
            <div class="chart-bar">
                <span class="chart-label">${domain}</span>
                <div class="chart-bar-bg">
                    <div class="chart-bar-fill" style="width: ${(count / maxCount) * 100}%">
                        ${count} tables
                    </div>
                </div>
            </div>
        `).join('');
    }

    renderFeedbackList(comments) {
        const container = document.getElementById('feedbackList');
        
        if (comments.length === 0) {
            container.innerHTML = '<p class="no-data">No feedback yet</p>';
            return;
        }

        container.innerHTML = comments.map(fb => `
            <div class="feedback-item">
                <span class="feedback-icon ${fb.is_helpful ? 'positive' : 'negative'}">
                    <i class="fas fa-${fb.is_helpful ? 'thumbs-up' : 'thumbs-down'}"></i>
                </span>
                <div class="feedback-content">
                    <div class="feedback-query">${this.escapeHtml(fb.query)}</div>
                    ${fb.comment ? `<div class="feedback-comment">"${this.escapeHtml(fb.comment)}"</div>` : ''}
                </div>
            </div>
        `).join('');
    }

    async showTableDetails(schema, table) {
        try {
            const response = await fetch(`${this.baseUrl}/discovery/table/${schema}/${table}`);
            const data = await response.json();

            document.getElementById('modalTitle').textContent = `${schema}.${table}`;
            document.getElementById('modalBody').innerHTML = this.renderTableDetails(data);
            document.getElementById('tableModal').classList.remove('hidden');
        } catch (error) {
            console.error('Failed to load table details:', error);
        }
    }

    renderTableDetails(table) {
        return `
            <div class="detail-section">
                <h4>Description</h4>
                <p class="detail-value">${table.description || 'No description available'}</p>
            </div>
            
            <div class="detail-section">
                <h4>Metadata</h4>
                <div class="detail-grid">
                    <p><strong>Database:</strong> ${table.database}</p>
                    <p><strong>Type:</strong> ${table.type}</p>
                    <p><strong>Domain:</strong> ${table.data_domain}</p>
                    <p><strong>Priority:</strong> ${table.priority}</p>
                    <p><strong>Row Count:</strong> ${table.row_count?.toLocaleString() || 'Unknown'}</p>
                    <p><strong>Query Count:</strong> ${table.query_count || 0}</p>
                    ${table.is_pii ? '<p><strong>⚠️ Contains PII</strong></p>' : ''}
                    ${table.is_sensitive ? '<p><strong>🔒 Sensitive Data</strong></p>' : ''}
                </div>
            </div>
            
            <div class="detail-section">
                <h4>Tags</h4>
                <div class="result-tags">
                    ${(table.tags || []).map(tag => `<span class="tag">${tag}</span>`).join('') || 'No tags'}
                </div>
            </div>
            
            <div class="detail-section">
                <h4>Columns (${table.columns?.length || 0})</h4>
                <table class="columns-table">
                    <thead>
                        <tr>
                            <th>Name</th>
                            <th>Type</th>
                            <th>Nullable</th>
                            <th>Description</th>
                        </tr>
                    </thead>
                    <tbody>
                        ${(table.columns || []).map(col => `
                            <tr>
                                <td>
                                    ${col.primary_key ? '🔑 ' : ''}
                                    ${col.foreign_key ? '🔗 ' : ''}
                                    ${col.is_pii ? '⚠️ ' : ''}
                                    ${col.name}
                                </td>
                                <td>${col.data_type}</td>
                                <td>${col.nullable ? 'Yes' : 'No'}</td>
                                <td>${col.description || '-'}</td>
                            </tr>
                        `).join('')}
                    </tbody>
                </table>
            </div>
        `;
    }

    closeModal() {
        document.getElementById('tableModal').classList.add('hidden');
    }

    async runEnrichment() {
        const btn = document.getElementById('enrichBtn');
        const originalText = btn.innerHTML;
        btn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Running...';
        btn.disabled = true;

        try {
            const response = await fetch(`${this.baseUrl}/catalog/enrich`, {
                method: 'POST'
            });
            const result = await response.json();

            alert(`Enrichment complete!\n- Priority updates: ${result.priority_updates}\n- Tags added: ${result.auto_tags_added}\n- Tables processed: ${result.tables_processed}`);
            
            this.loadCatalog();
        } catch (error) {
            console.error('Enrichment failed:', error);
            alert('Enrichment failed. Please try again.');
        } finally {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }
    }

    showLoading(show) {
        document.getElementById('loadingState').classList.toggle('hidden', !show);
    }

    hideResults() {
        document.getElementById('resultsSection').classList.add('hidden');
    }

    showError(message) {
        const resultsSection = document.getElementById('resultsSection');
        const resultsContainer = document.getElementById('resultsContainer');
        
        resultsSection.classList.remove('hidden');
        resultsContainer.innerHTML = `
            <div class="error-message">
                <i class="fas fa-exclamation-circle"></i>
                <p>${message}</p>
            </div>
        `;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    debounce(func, wait) {
        let timeout;
        return function executedFunction(...args) {
            const later = () => {
                clearTimeout(timeout);
                func(...args);
            };
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
        };
    }
}

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    window.app = new DataDiscoveryApp();
});
