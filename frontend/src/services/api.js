// Centralized API client for communicating with the WarmthLoop FastAPI backend.
// All HTTP calls go through this file so the base URL, headers, query building,
// and error handling stay consistent across the entire frontend.

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

function formatErrorMessage(status, statusText, payload) {
  if (payload && typeof payload === "object") {
    if (typeof payload.detail === "string") {
      return payload.detail;
    }
    if (Array.isArray(payload.detail) && payload.detail.length > 0) {
      return payload.detail
        .map((err) => {
          const field = Array.isArray(err.loc) ? err.loc[err.loc.length - 1] : "field";
          return `${field}: ${err.msg}`;
        })
        .join("; ");
    }
  }
  return `Request failed (${status}): ${statusText || "Unknown error"}`;
}

async function request(path, options = {}) {
  const url = `${API_BASE_URL}${path}`;

  const response = await fetch(url, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    let errorPayload = null;
    try {
      errorPayload = await response.json();
    } catch {
      errorPayload = null;
    }
    throw new Error(
      formatErrorMessage(response.status, response.statusText, errorPayload)
    );
  }

  // DELETE /items/{id} returns 204 No Content with an empty body.
  if (response.status === 204) {
    return null;
  }

  return response.json();
}

export function getHealthStatus() {
  return request("/health");
}

export function getItems(filters = {}) {
  const params = new URLSearchParams();

  if (filters.search && filters.search.trim()) {
    params.set("search", filters.search.trim());
  }
  if (filters.category) {
    params.set("category", filters.category);
  }
  if (filters.type) {
    params.set("type", filters.type);
  }
  if (filters.status) {
    params.set("status", filters.status);
  }

  const query = params.toString();
  return request(query ? `/items?${query}` : "/items");
}

export function getItemById(itemId) {
  return request(`/items/${encodeURIComponent(itemId)}`);
}

export function createItem(itemData) {
  return request("/items", {
    method: "POST",
    body: JSON.stringify(itemData),
  });
}

export function deleteItem(itemId) {
  return request(`/items/${encodeURIComponent(itemId)}`, {
    method: "DELETE",
  });
}

export function reserveItem(itemId, requesterName) {
  return request(`/items/${encodeURIComponent(itemId)}/reserve`, {
    method: "POST",
    body: JSON.stringify({ requester_name: requesterName }),
  });
}

export function getReservations(filters = {}) {
  const params = new URLSearchParams();

  if (filters.requester_name && filters.requester_name.trim()) {
    params.set("requester_name", filters.requester_name.trim());
  }
  if (filters.status) {
    params.set("status", filters.status);
  }

  const query = params.toString();
  return request(query ? `/reservations?${query}` : "/reservations");
}

export function getReservationById(reservationId) {
  return request(`/reservations/${encodeURIComponent(reservationId)}`);
}

export function collectReservation(reservationId) {
  return request(`/reservations/${encodeURIComponent(reservationId)}/collect`, {
    method: "POST",
  });
}

export function completeReservation(reservationId, options = {}) {
  return request(`/reservations/${encodeURIComponent(reservationId)}/complete`, {
    method: "POST",
    body: JSON.stringify({
      returned_confirmed: Boolean(options.returned_confirmed),
    }),
  });
}

export function cancelReservation(reservationId) {
  return request(`/reservations/${encodeURIComponent(reservationId)}/cancel`, {
    method: "POST",
  });
}

export { API_BASE_URL };
