import { useState } from "react";
import {
  ITEM_CATEGORIES,
  ITEM_CONDITIONS,
  ITEM_TYPES,
} from "../constants/items";

const INITIAL_FORM = {
  name: "",
  description: "",
  category: "jacket",
  type: "DONATION",
  condition: "good",
  owner_name: "",
};

function validateForm(values) {
  const errors = {};
  const name = values.name.trim();
  const description = values.description.trim();
  const ownerName = values.owner_name.trim();

  if (name.length < 2) {
    errors.name = "Item name must be at least 2 characters.";
  } else if (name.length > 100) {
    errors.name = "Item name must be 100 characters or fewer.";
  }

  if (description.length < 5) {
    errors.description = "Description must be at least 5 characters.";
  } else if (description.length > 500) {
    errors.description = "Description must be 500 characters or fewer.";
  }

  if (!ITEM_CATEGORIES.some((c) => c.value === values.category)) {
    errors.category = "Please select a valid category.";
  }

  if (!ITEM_TYPES.some((t) => t.value === values.type)) {
    errors.type = "Please select Donation or Lending.";
  }

  if (!ITEM_CONDITIONS.some((c) => c.value === values.condition)) {
    errors.condition = "Please select a valid condition.";
  }

  if (ownerName.length < 2) {
    errors.owner_name = "Your name must be at least 2 characters.";
  } else if (ownerName.length > 80) {
    errors.owner_name = "Your name must be 80 characters or fewer.";
  }

  return errors;
}

function ItemForm({ onSubmit, onCancel }) {
  const [values, setValues] = useState(INITIAL_FORM);
  const [fieldErrors, setFieldErrors] = useState({});
  const [submitError, setSubmitError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const handleChange = (field) => (event) => {
    const nextValue = event.target.value;
    setValues((prev) => ({ ...prev, [field]: nextValue }));
    if (fieldErrors[field]) {
      setFieldErrors((prev) => ({ ...prev, [field]: "" }));
    }
    if (submitError) {
      setSubmitError("");
    }
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    const errors = validateForm(values);
    if (Object.keys(errors).length > 0) {
      setFieldErrors(errors);
      return;
    }

    setSubmitting(true);
    setSubmitError("");

    try {
      await onSubmit({
        name: values.name.trim(),
        description: values.description.trim(),
        category: values.category,
        type: values.type,
        condition: values.condition,
        owner_name: values.owner_name.trim(),
      });
      setValues(INITIAL_FORM);
      setFieldErrors({});
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : "Failed to create listing."
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <section className="form-card" aria-labelledby="add-item-heading">
      <div className="form-header">
        <h2 id="add-item-heading">Share a Winter Essential</h2>
        <p>List a jacket, blanket, sweater, gloves, or other warm item for your campus.</p>
      </div>

      {submitError && (
        <div className="banner banner-error" role="alert">
          {submitError}
        </div>
      )}

      <form onSubmit={handleSubmit} noValidate className="item-form">
        <div className="form-row">
          <div className="form-field">
            <label htmlFor="item-name">Item name *</label>
            <input
              id="item-name"
              type="text"
              placeholder="e.g. Wool Winter Blanket"
              value={values.name}
              onChange={handleChange("name")}
              aria-invalid={Boolean(fieldErrors.name)}
            />
            {fieldErrors.name && (
              <span className="field-error">{fieldErrors.name}</span>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="owner-name">Your name *</label>
            <input
              id="owner-name"
              type="text"
              placeholder="e.g. Priya Sharma"
              value={values.owner_name}
              onChange={handleChange("owner_name")}
              aria-invalid={Boolean(fieldErrors.owner_name)}
            />
            {fieldErrors.owner_name && (
              <span className="field-error">{fieldErrors.owner_name}</span>
            )}
          </div>
        </div>

        <div className="form-field">
          <label htmlFor="item-description">Description *</label>
          <textarea
            id="item-description"
            rows={3}
            placeholder="Include size, warmth, pickup hostel/block, or any helpful note..."
            value={values.description}
            onChange={handleChange("description")}
            aria-invalid={Boolean(fieldErrors.description)}
          />
          {fieldErrors.description && (
            <span className="field-error">{fieldErrors.description}</span>
          )}
        </div>

        <div className="form-row form-row-3">
          <div className="form-field">
            <label htmlFor="item-category">Category *</label>
            <select
              id="item-category"
              value={values.category}
              onChange={handleChange("category")}
            >
              {ITEM_CATEGORIES.map((cat) => (
                <option key={cat.value} value={cat.value}>
                  {cat.label}
                </option>
              ))}
            </select>
            {fieldErrors.category && (
              <span className="field-error">{fieldErrors.category}</span>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="item-type">Listing type *</label>
            <select
              id="item-type"
              value={values.type}
              onChange={handleChange("type")}
            >
              {ITEM_TYPES.map((type) => (
                <option key={type.value} value={type.value}>
                  {type.label}
                </option>
              ))}
            </select>
            {fieldErrors.type && (
              <span className="field-error">{fieldErrors.type}</span>
            )}
          </div>

          <div className="form-field">
            <label htmlFor="item-condition">Condition *</label>
            <select
              id="item-condition"
              value={values.condition}
              onChange={handleChange("condition")}
            >
              {ITEM_CONDITIONS.map((cond) => (
                <option key={cond.value} value={cond.value}>
                  {cond.label}
                </option>
              ))}
            </select>
            {fieldErrors.condition && (
              <span className="field-error">{fieldErrors.condition}</span>
            )}
          </div>
        </div>

        <div className="form-actions">
          <button type="submit" className="btn-primary" disabled={submitting}>
            {submitting ? "Publishing..." : "Publish Listing"}
          </button>
          <button
            type="button"
            className="btn-secondary"
            onClick={onCancel}
            disabled={submitting}
          >
            Cancel
          </button>
        </div>
      </form>
    </section>
  );
}

export default ItemForm;
