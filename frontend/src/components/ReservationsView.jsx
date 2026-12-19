import { RESERVATION_STATUSES } from "../constants/items";
import ReservationCard from "./ReservationCard";

function ReservationsView({
  reservations,
  filters,
  loading,
  error,
  busyMap,
  onChangeFilters,
  onClearFilters,
  onRetry,
  onCollect,
  onComplete,
  onCancel,
  onBrowse,
}) {
  const hasActiveFilters = Boolean(
    filters.requester_name.trim() || filters.status
  );

  return (
    <section aria-labelledby="reservations-heading">
      <div className="hero">
        <div>
          <p className="eyebrow">Reservation Tracking</p>
          <h1 id="reservations-heading">My Reservations</h1>
          <p className="hero-copy">
            Track pickup, return, and completion status for reserved winter
            essentials. Requester names are self-reported (no login or identity
            verification yet).
          </p>
        </div>
        <button type="button" className="btn-secondary" onClick={onBrowse}>
          Browse Essentials
        </button>
      </div>

      <section
        className="filters-panel filters-panel-reservations"
        aria-label="Filter reservations"
      >
        <div className="filter-group filter-search">
          <label htmlFor="requester-filter">Filter by requester name</label>
          <input
            id="requester-filter"
            type="search"
            placeholder="e.g. Aarav, Rohan..."
            value={filters.requester_name}
            onChange={(e) =>
              onChangeFilters({ ...filters, requester_name: e.target.value })
            }
          />
        </div>

        <div className="filter-group">
          <label htmlFor="reservation-status-filter">Status</label>
          <select
            id="reservation-status-filter"
            value={filters.status}
            onChange={(e) =>
              onChangeFilters({ ...filters, status: e.target.value })
            }
          >
            <option value="">All statuses</option>
            {RESERVATION_STATUSES.map((st) => (
              <option key={st.value} value={st.value}>
                {st.label}
              </option>
            ))}
          </select>
        </div>

        {hasActiveFilters && (
          <button
            type="button"
            className="btn-secondary filter-clear"
            onClick={onClearFilters}
          >
            Reset
          </button>
        )}
      </section>

      {error && (
        <div className="state-card state-error" role="alert">
          <h2>Could not load reservations</h2>
          <p>{error}</p>
          <button type="button" className="btn-primary" onClick={onRetry}>
            Retry
          </button>
        </div>
      )}

      {!error && loading && (
        <div className="state-card" aria-live="polite">
          <div className="spinner" aria-hidden="true" />
          <p>Loading reservations...</p>
        </div>
      )}

      {!error && !loading && reservations.length === 0 && (
        <div className="state-card state-empty">
          <h2>
            {hasActiveFilters
              ? "No matching reservations"
              : "No reservations yet"}
          </h2>
          <p>
            {hasActiveFilters
              ? "Try a different requester name or status filter."
              : "Browse available winter essentials and click Request Item to reserve one."}
          </p>
          {hasActiveFilters ? (
            <button
              type="button"
              className="btn-secondary"
              onClick={onClearFilters}
            >
              Show all reservations
            </button>
          ) : (
            <button type="button" className="btn-primary" onClick={onBrowse}>
              Browse Available Items
            </button>
          )}
        </div>
      )}

      {!error && !loading && reservations.length > 0 && (
        <>
          <div className="results-bar">
            <p>
              Showing <strong>{reservations.length}</strong>{" "}
              {reservations.length === 1 ? "reservation" : "reservations"}
              {hasActiveFilters ? " matching your filters" : ""}
            </p>
          </div>
          <div className="items-grid">
            {reservations.map((reservation) => (
              <ReservationCard
                key={reservation.reservation_id}
                reservation={reservation}
                busyAction={busyMap[reservation.reservation_id] || ""}
                onCollect={onCollect}
                onComplete={onComplete}
                onCancel={onCancel}
              />
            ))}
          </div>
        </>
      )}
    </section>
  );
}

export default ReservationsView;
