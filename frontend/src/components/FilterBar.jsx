export default function FilterBar({ filters, onChange }) {
  function set(key, val) {
    onChange((prev) => {
      const next = { ...prev };
      if (val) next[key] = val;
      else delete next[key];
      return next;
    });
  }

  return (
    <div className="filter-bar">
      <div className="filter-search-group">
        <i className="fa-solid fa-magnifying-glass search-icon"></i>
        <input
          type="text"
          className="filter-select search-input"
          placeholder="Search tasks..."
          value={filters.search || ""}
          onChange={(e) => set("search", e.target.value)}
        />
      </div>

      <select
        className="filter-select"
        value={filters.category || ""}
        onChange={(e) => set("category", e.target.value)}
      >
        <option value="">All Categories</option>
        <option value="work">Work</option>
        <option value="personal">Personal</option>
        <option value="urgent">Urgent</option>
        <option value="other">Other</option>
      </select>

      <select
        className="filter-select"
        value={filters.status || ""}
        onChange={(e) => set("status", e.target.value)}
      >
        <option value="">All Statuses</option>
        <option value="pending">Pending</option>
        <option value="in_progress">In Progress</option>
        <option value="done">Done</option>
      </select>

      <select
        className="filter-select"
        value={filters.priority || ""}
        onChange={(e) => set("priority", e.target.value)}
      >
        <option value="">All Priorities</option>
        <option value="low">Low</option>
        <option value="medium">Medium</option>
        <option value="high">High</option>
      </select>

      {Object.keys(filters).length > 0 && (
        <button className="btn-ghost btn-sm" onClick={() => onChange({})}>
          <i className="fa-solid fa-xmark mr-1"></i> Clear
        </button>
      )}
    </div>
  );
}
