import { useCallback, useEffect, useState } from "react";
import ItemCard from "./components/ItemCard";
import ItemFilters from "./components/ItemFilters";
import ItemForm from "./components/ItemForm";
import Navbar from "./components/Navbar";
import ReservationsView from "./components/ReservationsView";
import {
  cancelReservation,
  collectReservation,
  completeReservation,
  createItem,
  deleteItem,
  getHealthStatus,
  getItems,
  getReservations,
  reserveItem,
} from "./services/api";

const EMPTY_ITEM_FILTERS = {
  search: "",
  category: "",
  type: "",
  status: "",
};

const EMPTY_RESERVATION_FILTERS = {
  requester_name: "",
  status: "",
};

function App() {
  const [activeView, setActiveView] = useState("browse");
  const [backendOnline, setBackendOnline] = useState(null);

  const [items, setItems] = useState([]);
  const [itemFilters, setItemFilters] = useState(EMPTY_ITEM_FILTERS);
  const [itemsLoading, setItemsLoading] = useState(true);
  const [itemsError, setItemsError] = useState("");
  const [deletingId, setDeletingId] = useState("");

  const [reservations, setReservations] = useState([]);
  const [reservationFilters, setReservationFilters] = useState(
    EMPTY_RESERVATION_FILTERS
  );
  const [reservationsLoading, setReservationsLoading] = useState(true);
  const [reservationsError, setReservationsError] = useState("");
  const [busyReservationMap, setBusyReservationMap] = useState({});

  const [notice, setNotice] = useState(null);
  const [actionError, setActionError] = useState("");

  const hasActiveItemFilters = Boolean(
    itemFilters.search.trim() ||
      itemFilters.category ||
      itemFilters.type ||
      itemFilters.status
  );

  const checkHealth = useCallback(async () => {
    try {
      await getHealthStatus();
      setBackendOnline(true);
    } catch {
      setBackendOnline(false);
    }
  }, []);

  const loadItems = useCallback(async (activeFilters) => {
    setItemsLoading(true);
    setItemsError("");

    try {
      const data = await getItems(activeFilters);
      setItems(data);
      setBackendOnline(true);
    } catch (err) {
      setItems([]);
      setItemsError(
        err instanceof Error
          ? err.message
          : "Could not load winter essentials from the server."
      );
      setBackendOnline(false);
    } finally {
      setItemsLoading(false);
    }
  }, []);

  const loadReservations = useCallback(async (activeFilters) => {
    setReservationsLoading(true);
    setReservationsError("");

    try {
      const data = await getReservations(activeFilters);
      setReservations(data);
      setBackendOnline(true);
    } catch (err) {
      setReservations([]);
      setReservationsError(
        err instanceof Error
          ? err.message
          : "Could not load reservations from the server."
      );
      setBackendOnline(false);
    } finally {
      setReservationsLoading(false);
    }
  }, []);

  useEffect(() => {
    checkHealth();
  }, [checkHealth]);

  useEffect(() => {
    loadItems(itemFilters);
  }, [itemFilters, loadItems]);

  useEffect(() => {
    loadReservations(reservationFilters);
  }, [reservationFilters, loadReservations]);

  const switchView = (view) => {
    setActionError("");
    if (view === "add") {
      setNotice(null);
    }
    setActiveView(view);
  };

  const handleCreateItem = async (itemData) => {
    const created = await createItem(itemData);
    setActionError("");
    setNotice({
      message: `"${created.name}" has been posted to WarmthLoop.`,
    });
    setItemFilters(EMPTY_ITEM_FILTERS);
    setActiveView("browse");
    await loadItems(EMPTY_ITEM_FILTERS);
  };

  const handleDeleteItem = async (itemId) => {
    setDeletingId(itemId);
    setActionError("");
    setNotice(null);

    try {
      await deleteItem(itemId);
      setNotice({ message: "Listing removed." });
      await loadItems(itemFilters);
    } catch (err) {
      setActionError(
        err instanceof Error ? err.message : "Could not delete listing."
      );
    } finally {
      setDeletingId("");
    }
  };

  const handleReserveItem = async (itemId, requesterName) => {
    setActionError("");
    setNotice(null);

    try {
      const reservation = await reserveItem(itemId, requesterName);
      setNotice({
        message: `Reserved "${reservation.item_name}" for ${reservation.requester_name}. Reservation ID: ${reservation.reservation_id}`,
        ctaLabel: "View My Reservations",
        ctaView: "reservations",
      });
      await Promise.all([
        loadItems(itemFilters),
        loadReservations(reservationFilters),
      ]);
    } catch (err) {
      // Reload items so status reflects any concurrent reservation conflict (409).
      await loadItems(itemFilters);
      throw err;
    }
  };

  const runReservationAction = async (reservationId, actionName, fn, successMessage) => {
    setBusyReservationMap((prev) => ({ ...prev, [reservationId]: actionName }));
    setActionError("");
    setNotice(null);

    try {
      const updated = await fn();
      setNotice({ message: successMessage(updated) });
      await Promise.all([
        loadReservations(reservationFilters),
        loadItems(itemFilters),
      ]);
    } catch (err) {
      setActionError(
        err instanceof Error ? err.message : "Reservation action failed."
      );
      await Promise.all([
        loadReservations(reservationFilters),
        loadItems(itemFilters),
      ]);
    } finally {
      setBusyReservationMap((prev) => {
        const next = { ...prev };
        delete next[reservationId];
        return next;
      });
    }
  };

  const handleCollect = (reservationId) =>
    runReservationAction(
      reservationId,
      "collect",
      () => collectReservation(reservationId),
      (res) => `Marked "${res.item_name}" as collected.`
    );

  const handleComplete = (reservationId, options) =>
    runReservationAction(
      reservationId,
      "complete",
      () => completeReservation(reservationId, options),
      (res) =>
        res.item_type === "LENDING"
          ? `Returned "${res.item_name}". The item is now available again.`
          : `Confirmed receipt of "${res.item_name}". Donation completed.`
    );

  const handleCancel = (reservationId) =>
    runReservationAction(
      reservationId,
      "cancel",
      () => cancelReservation(reservationId),
      (res) => `Cancelled reservation for "${res.item_name}". The item is available again.`
    );

  return (
    <div className="app-shell">
      <Navbar
        activeView={activeView}
        onChangeView={switchView}
        backendOnline={backendOnline}
        itemCount={itemsLoading ? undefined : items.length}
        reservationCount={
          reservationsLoading ? undefined : reservations.length
        }
      />

      <main className="container">
        {notice && activeView !== "add" && (
          <div className="banner banner-success" role="status">
            <div className="banner-content">
              <span>{notice.message}</span>
              {notice.ctaLabel && notice.ctaView && (
                <button
                  type="button"
                  className="banner-link"
                  onClick={() => switchView(notice.ctaView)}
                >
                  {notice.ctaLabel}
                </button>
              )}
            </div>
            <button
              type="button"
              className="banner-close"
              onClick={() => setNotice(null)}
              aria-label="Dismiss message"
            >
              ×
            </button>
          </div>
        )}

        {actionError && activeView !== "add" && (
          <div className="banner banner-error" role="alert">
            <span>{actionError}</span>
            <button
              type="button"
              className="banner-close"
              onClick={() => setActionError("")}
              aria-label="Dismiss error"
            >
              ×
            </button>
          </div>
        )}

        {activeView === "browse" && (
          <>
            <section className="hero">
              <div>
                <p className="eyebrow">Campus Winter Essentials Exchange</p>
                <h1>Keep every student warm this winter.</h1>
                <p className="hero-copy">
                  Browse donated and lendable jackets, blankets, sweaters, and
                  gloves shared across campus.
                </p>
              </div>
              <button
                type="button"
                className="btn-primary hero-cta"
                onClick={() => switchView("add")}
              >
                + Share an Item
              </button>
            </section>

            <ItemFilters
              filters={itemFilters}
              onChange={setItemFilters}
              onClear={() => setItemFilters(EMPTY_ITEM_FILTERS)}
            />

            {itemsError && (
              <div className="state-card state-error" role="alert">
                <h2>Could not reach WarmthLoop API</h2>
                <p>{itemsError}</p>
                <button
                  type="button"
                  className="btn-primary"
                  onClick={() => loadItems(itemFilters)}
                >
                  Retry
                </button>
              </div>
            )}

            {!itemsError && itemsLoading && (
              <div className="state-card" aria-live="polite">
                <div className="spinner" aria-hidden="true" />
                <p>Loading available winter essentials...</p>
              </div>
            )}

            {!itemsError && !itemsLoading && items.length === 0 && (
              <div className="state-card state-empty">
                <h2>
                  {hasActiveItemFilters
                    ? "No matching winter items"
                    : "No winter essentials listed yet"}
                </h2>
                <p>
                  {hasActiveItemFilters
                    ? "Try adjusting your search or clearing the active filters."
                    : "Be the first to donate or lend a warm item to your campus."}
                </p>
                {hasActiveItemFilters ? (
                  <button
                    type="button"
                    className="btn-secondary"
                    onClick={() => setItemFilters(EMPTY_ITEM_FILTERS)}
                  >
                    Show all items
                  </button>
                ) : (
                  <button
                    type="button"
                    className="btn-primary"
                    onClick={() => switchView("add")}
                  >
                    + Add the First Item
                  </button>
                )}
              </div>
            )}

            {!itemsError && !itemsLoading && items.length > 0 && (
              <section aria-label="Available winter essentials">
                <div className="results-bar">
                  <p>
                    Showing <strong>{items.length}</strong>{" "}
                    {items.length === 1 ? "item" : "items"}
                    {hasActiveItemFilters ? " matching your filters" : ""}
                  </p>
                </div>
                <div className="items-grid">
                  {items.map((item) => (
                    <ItemCard
                      key={item.item_id}
                      item={item}
                      onDelete={handleDeleteItem}
                      onReserve={handleReserveItem}
                      deleting={deletingId === item.item_id}
                    />
                  ))}
                </div>
              </section>
            )}
          </>
        )}

        {activeView === "reservations" && (
          <ReservationsView
            reservations={reservations}
            filters={reservationFilters}
            loading={reservationsLoading}
            error={reservationsError}
            busyMap={busyReservationMap}
            onChangeFilters={setReservationFilters}
            onClearFilters={() =>
              setReservationFilters(EMPTY_RESERVATION_FILTERS)
            }
            onRetry={() => loadReservations(reservationFilters)}
            onCollect={handleCollect}
            onComplete={handleComplete}
            onCancel={handleCancel}
            onBrowse={() => switchView("browse")}
          />
        )}

        {activeView === "add" && (
          <ItemForm
            onSubmit={handleCreateItem}
            onCancel={() => switchView("browse")}
          />
        )}
      </main>
    </div>
  );
}

export default App;
