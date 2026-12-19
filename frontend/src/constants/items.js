export const ITEM_CATEGORIES = [
  { value: "jacket", label: "Jacket" },
  { value: "blanket", label: "Blanket" },
  { value: "sweater", label: "Sweater" },
  { value: "gloves", label: "Gloves" },
  { value: "other", label: "Other" },
];

export const ITEM_TYPES = [
  { value: "DONATION", label: "Donation" },
  { value: "LENDING", label: "Lending" },
];

export const ITEM_CONDITIONS = [
  { value: "new", label: "New" },
  { value: "good", label: "Good" },
  { value: "usable", label: "Usable" },
];

export const ITEM_STATUSES = [
  { value: "AVAILABLE", label: "Available" },
  { value: "RESERVED", label: "Reserved" },
  { value: "COMPLETED", label: "Completed" },
];

export const RESERVATION_STATUSES = [
  { value: "RESERVED", label: "Reserved" },
  { value: "COLLECTED", label: "Collected" },
  { value: "COMPLETED", label: "Completed" },
  { value: "CANCELLED", label: "Cancelled" },
];

export function formatLabel(value) {
  if (!value) return "";
  return value.charAt(0).toUpperCase() + value.slice(1).toLowerCase();
}

export function formatDateTime(value) {
  if (!value) return "—";
  return new Date(value).toLocaleString(undefined, {
    month: "short",
    day: "numeric",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}
