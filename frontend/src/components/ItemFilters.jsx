import {
  ITEM_CATEGORIES,
  ITEM_STATUSES,
  ITEM_TYPES,
} from "../constants/items";

function ItemFilters({ filters, onChange, onClear }) {
  const hasActiveFilters = Boolean(
    filters.search.trim() || filters.category || filters.type || filters.status
  );

  return (
    <section className="filters-panel" aria-label="Search and filter items">
      <div className="filter-group filter-search">
        <label htmlFor="search-input">Search by name</label>
        <input
          id="search-input"
          type="search"
          placeholder="e.g. puffer jacket, wool gloves..."
          value={filters.search}
          onChange={(e) => onChange({ ...filters, search: e.target.value })}
        />
      </div>

      <div className="filter-group">
        <label htmlFor="category-filter">Category</label>
        <select
          id="category-filter"
          value={filters.category}
          onChange={(e) => onChange({ ...filters, category: e.target.value })}
        >
          <option value="">All categories</option>
          {ITEM_CATEGORIES.map((cat) => (
            <option key={cat.value} value={cat.value}>
              {cat.label}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="type-filter">Type</label>
        <select
          id="type-filter"
          value={filters.type}
          onChange={(e) => onChange({ ...filters, type: e.target.value })}
        >
          <option value="">All types</option>
          {ITEM_TYPES.map((type) => (
            <option key={type.value} value={type.value}>
              {type.label}
            </option>
          ))}
        </select>
      </div>

      <div className="filter-group">
        <label htmlFor="status-filter">Status</label>
        <select
          id="status-filter"
          value={filters.status}
          onChange={(e) => onChange({ ...filters, status: e.target.value })}
        >
          <option value="">All statuses</option>
          {ITEM_STATUSES.map((status) => (
            <option key={status.value} value={status.value}>
              {status.label}
            </option>
          ))}
        </select>
      </div>

      {hasActiveFilters && (
        <button
          type="button"
          className="btn-secondary filter-clear"
          onClick={onClear}
        >
          Clear filters
        </button>
      )}
    </section>
  );
}

export default ItemFilters;
