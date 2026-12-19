import { useState } from "react";
import { formatDateTime, formatLabel } from "../constants/items";

function ReservationCard({
  reservation,
  busyAction,
  onCollect,
  onComplete,
  onCancel,
}) {
  // Tracks which action is awaiting confirmation: "collect" | "complete" | "cancel" | ""
  const [confirming, setConfirming] = useState("");
  const [returnChecked, setReturnChecked] = useState(false);

  const isLending = reservation.item_type === "LENDING";
  const isReserved = reservation.status === "RESERVED";
  const isCollected = reservation.status === "COLLECTED";
  const isBusy = Boolean(busyAction);

  const closeConfirm = () => {
    setConfirming("");
    setReturnChecked(false);
  };

  const handleConfirm = async () => {
    const action = confirming;
    if (action === "collect") {
      await onCollect(reservation.reservation_id);
    } else if (action === "complete") {
      await onComplete(reservation.reservation_id, {
        returned_confirmed: isLending ? returnChecked : false,
      });
    } else if (action === "cancel") {
      await onCancel(reservation.reservation_id);
    }
    closeConfirm();
  };

  return (
    <article className="reservation-card">
      <div className="item-card-top">
        <span
          className={`type-badge ${
            isLending ? "type-lending" : "type-donation"
          }`}
        >
          {formatLabel(reservation.item_type)}
        </span>
        <span
          className={`status-pill res-status-${reservation.status.toLowerCase()}`}
        >
          {formatLabel(reservation.status)}
        </span>
      </div>

      <h3 className="item-title">{reservation.item_name}</h3>

      <p className="reservation-id">
        ID: <code>{reservation.reservation_id}</code>
      </p>

      <dl className="item-meta">
        <div>
          <dt>Requested by</dt>
          <dd>{reservation.requester_name}</dd>
        </div>
        <div>
          <dt>Shared by</dt>
          <dd>{reservation.owner_name}</dd>
        </div>
        <div>
          <dt>Reserved on</dt>
          <dd>{formatDateTime(reservation.created_at)}</dd>
        </div>
        <div>
          <dt>Collected on</dt>
          <dd>{formatDateTime(reservation.collected_at)}</dd>
        </div>
        {reservation.completed_at && (
          <div className="meta-span-2">
            <dt>Completed on</dt>
            <dd>{formatDateTime(reservation.completed_at)}</dd>
          </div>
        )}
      </dl>

      {(isReserved || isCollected) && (
        <div className="reservation-actions">
          {confirming === "" && isReserved && (
            <>
              <button
                type="button"
                className="btn-primary btn-sm"
                onClick={() => setConfirming("collect")}
                disabled={isBusy}
              >
                Mark as Collected
              </button>
              <button
                type="button"
                className="btn-ghost btn-delete"
                onClick={() => setConfirming("cancel")}
                disabled={isBusy}
              >
                Cancel Reservation
              </button>
            </>
          )}

          {confirming === "" && isCollected && (
            <button
              type="button"
              className="btn-primary btn-sm"
              onClick={() => setConfirming("complete")}
              disabled={isBusy}
            >
              {isLending ? "Mark Returned & Complete" : "Confirm Receipt"}
            </button>
          )}

          {confirming === "collect" && (
            <div className="confirm-panel">
              <p>Confirm that this item has been physically collected?</p>
              <div className="confirm-buttons">
                <button
                  type="button"
                  className="btn-primary btn-sm"
                  onClick={handleConfirm}
                  disabled={isBusy}
                >
                  {busyAction === "collect" ? "Updating..." : "Yes, Mark Collected"}
                </button>
                <button
                  type="button"
                  className="btn-ghost"
                  onClick={closeConfirm}
                  disabled={isBusy}
                >
                  Back
                </button>
              </div>
            </div>
          )}

          {confirming === "cancel" && (
            <div className="confirm-panel confirm-panel-danger">
              <p>Cancel this reservation and make the item available again?</p>
              <div className="confirm-buttons">
                <button
                  type="button"
                  className="btn-danger"
                  onClick={handleConfirm}
                  disabled={isBusy}
                >
                  {busyAction === "cancel" ? "Cancelling..." : "Yes, Cancel"}
                </button>
                <button
                  type="button"
                  className="btn-ghost"
                  onClick={closeConfirm}
                  disabled={isBusy}
                >
                  Keep Reservation
                </button>
              </div>
            </div>
          )}

          {confirming === "complete" && (
            <div className="confirm-panel">
              {isLending ? (
                <>
                  <p>
                    Completing a lending reservation restores this item to{" "}
                    <strong>Available</strong>.
                  </p>
                  <label className="checkbox-label">
                    <input
                      type="checkbox"
                      checked={returnChecked}
                      onChange={(e) => setReturnChecked(e.target.checked)}
                      disabled={isBusy}
                    />
                    <span>I confirm the borrowed item has been returned.</span>
                  </label>
                  <div className="confirm-buttons">
                    <button
                      type="button"
                      className="btn-primary btn-sm"
                      onClick={handleConfirm}
                      disabled={isBusy || !returnChecked}
                    >
                      {busyAction === "complete"
                        ? "Completing..."
                        : "Confirm Return"}
                    </button>
                    <button
                      type="button"
                      className="btn-ghost"
                      onClick={closeConfirm}
                      disabled={isBusy}
                    >
                      Back
                    </button>
                  </div>
                </>
              ) : (
                <>
                  <p>
                    Confirm receipt of this donated item to complete the
                    exchange?
                  </p>
                  <div className="confirm-buttons">
                    <button
                      type="button"
                      className="btn-primary btn-sm"
                      onClick={handleConfirm}
                      disabled={isBusy}
                    >
                      {busyAction === "complete"
                        ? "Completing..."
                        : "Confirm Complete"}
                    </button>
                    <button
                      type="button"
                      className="btn-ghost"
                      onClick={closeConfirm}
                      disabled={isBusy}
                    >
                      Back
                    </button>
                  </div>
                </>
              )}
            </div>
          )}
        </div>
      )}
    </article>
  );
}

export default ReservationCard;
