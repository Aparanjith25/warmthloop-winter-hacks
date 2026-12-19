function Navbar({
  activeView,
  onChangeView,
  backendOnline,
  itemCount,
  reservationCount,
}) {
  return (
    <header className="navbar">
      <div className="navbar-inner">
        <button
          type="button"
          className="brand"
          onClick={() => onChangeView("browse")}
        >
          <span className="brand-mark" aria-hidden="true">
            WL
          </span>
          <span className="brand-text">
            <strong>WarmthLoop</strong>
            <span>Campus Winter Essentials</span>
          </span>
        </button>

        <nav className="nav-links" aria-label="Primary navigation">
          <button
            type="button"
            className={`nav-btn ${activeView === "browse" ? "active" : ""}`}
            onClick={() => onChangeView("browse")}
          >
            Browse{typeof itemCount === "number" ? ` (${itemCount})` : ""}
          </button>
          <button
            type="button"
            className={`nav-btn ${
              activeView === "reservations" ? "active" : ""
            }`}
            onClick={() => onChangeView("reservations")}
          >
            My Reservations
            {typeof reservationCount === "number"
              ? ` (${reservationCount})`
              : ""}
          </button>
          <button
            type="button"
            className={`nav-btn nav-btn-primary ${
              activeView === "add" ? "active" : ""
            }`}
            onClick={() => onChangeView("add")}
          >
            + Add Item
          </button>
          <span
            className={`api-dot ${
              backendOnline === null
                ? "api-checking"
                : backendOnline
                ? "api-online"
                : "api-offline"
            }`}
            title={
              backendOnline === null
                ? "Checking backend connection"
                : backendOnline
                ? "Backend API connected"
                : "Backend API unreachable"
            }
          >
            <span className="dot" />
            {backendOnline === null
              ? "API"
              : backendOnline
              ? "API Live"
              : "API Offline"}
          </span>
        </nav>
      </div>
    </header>
  );
}

export default Navbar;
