import { useState } from "react";
import { formatLabel } from "../constants/items";

function ItemCard({ item, onDelete, onReserve, deleting }) {
  const [confirmingDelete, setConfirmingDelete] = useState(false);
  const [requestOpen, setRequestOpen] = useState(false);
  const [requesterName, setRequesterName] = useState("");
  const [requestError, setRequestError] = useState("");
  const [reserving, setReserving] = useState(false);

  const createdDate = new Date(item.created_at).toLocaleDateString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
  });

  const isAvailable = item.status === "AVAILABLE";
  const isReserved = item.status === "RESERVED";

  const handleDeleteClick = () => {
    if (!confirmingDelete) {
      setConfirmingDelete(true);
      return;
    }
    onDelete(item.item_id);
  };

  const handleReserveSubmit = async (event) => {
    event.preventDefault();
    const trimmed = requesterName.trim();
    if (trimmed.length < 2) {
      setRequestError("Please enter your name (at least 2 characters).");
      return;
    }

    setReserving(true);
    setRequestError("");

    try {
      await onReserve(item.item_id, trimmed);
      setRequesterName("");
      setRequestOpen(false);
    } catch (err) {
      setRequestError(
        err instanceof Error ? err.message : "Could not reserve this item."
      );
    } finally {
      setReserving(false);
    }
  };

  return (
    <article className="item-card">
      <div className="item-card-top">
        <span
          className={`type-badge ${
            item.type === "DONATION" ? "type-donation" : "type-lending"
          }`}
        >
          {formatLabel(item.type)}
        </span>
        <span
          className={`status-pill status-${item.status.toLowerCase()}`}
        >
          {formatLabel(item.status)}
        </span>
      </div>

      <h3 className="item-title">{item.name}</h3>
      <p className="item-description">{item.description}</p>

      <dl className="item-meta">
        <div>
          <dt>Category</dt>
          <dd>{formatLabel(item.category)}</dd>
        </div>
        <div>
          <dt>Condition</dt>
          <dd>{formatLabel(item.condition)}</dd>
        </div>
        <div>
          <dt>Shared by</dt>
          <dd>{item.owner_name}</dd>
        </div>
        <div>
          <dt>Posted</dt>
          <dd>{createdDate}</dd>
        </div>
      </dl>

      {requestOpen && isAvailable && (
        <form
          className="inline-request-form"
          onSubmit={handleReserveSubmit}
          noValidate
        >
          <label htmlFor={`requester-${item.item_id}`}>
            Your name (self-reported)
          </label>
          <input
            id={`requester-${item.item_id}`}
            type="text"
            placeholder="e.g. Rohan Kumar"
            value={requesterName}
            onChange={(e) => {
              setRequesterName(e.target.value);
              if (requestError) setRequestError("");
            }}
            disabled={reserving}
            autoFocus
          />
          {requestError && <span className="field-error">{requestError}</span>}
          <div className="inline-request-actions">
            <button
              type="submit"
              className="btn-primary btn-sm"
              disabled={reserving}
            >
              {reserving ? "Reserving..." : "Confirm Request"}
            </button>
            <button
              type="button"
              className="btn-ghost"
              onClick={() => {
                setRequestOpen(false);
                setRequestError("");
                setRequesterName("");
              }}
              disabled={reserving}
            >
              Cancel
            </button>
          </div>
        </form>
      )}

      <div className="item-card-actions">
        {isAvailable && !requestOpen && (
          <button
            type="button"
            className="btn-primary btn-sm"
            onClick={() => {
              setConfirmingDelete(false);
              setRequestOpen(true);
            }}
            disabled={deleting}
          >
            Request Item
          </button>
        )}

        {isReserved && (
          <span className="reserved-note">Currently reserved</span>
        )}

        {!isReserved && !requestOpen && (
          confirmingDelete ? (
            <div className="confirm-delete">
              <button
                type="button"
                className="btn-danger"
                onClick={handleDeleteClick}
                disabled={deleting}
              >
                {deleting ? "Deleting..." : "Confirm delete"}
              </button>
              <button
                type="button"
                className="btn-ghost"
                onClick={() => setConfirmingDelete(false)}
                disabled={deleting}
              >
                Cancel
              </button>
            </div>
          ) : (
            <button
              type="button"
              className="btn-ghost btn-delete"
              onClick={handleDeleteClick}
              disabled={deleting}
            >
              Remove listing
            </button>
          )
        )}
      </div>
    </article>
  );
}

export default ItemCard;
