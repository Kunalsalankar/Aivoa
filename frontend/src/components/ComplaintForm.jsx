import { useSelector, useDispatch } from 'react-redux';
import { updateField, resetForm, saveComplaintAction } from '../store/complaintSlice';

const PLACEHOLDER = 'Awaiting AI extraction...';

function FormField({ label, field, type = 'text', options, unit, rows }) {
  const dispatch = useDispatch();
  const value = useSelector((state) => state.complaint.form[field]);
  const isExtracting = useSelector((state) => state.complaint.extraction.loading);

  const displayValue = value || '';
  const showPlaceholder = !displayValue && isExtracting;

  if (type === 'select') {
    return (
      <div className="form-field">
        <label>{label}</label>
        <select
          value={displayValue}
          onChange={(e) => dispatch(updateField({ field, value: e.target.value }))}
        >
          <option value="">{showPlaceholder ? PLACEHOLDER : `Select ${label}`}</option>
          {options.map((opt) => (
            <option key={opt.value} value={opt.value}>{opt.label}</option>
          ))}
        </select>
      </div>
    );
  }

  if (type === 'textarea') {
    return (
      <div className="form-field full-width">
        <label>{label}</label>
        <textarea
          rows={rows || 4}
          value={displayValue}
          placeholder={showPlaceholder ? PLACEHOLDER : `Enter ${label.toLowerCase()}...`}
          onChange={(e) => dispatch(updateField({ field, value: e.target.value }))}
        />
      </div>
    );
  }

  return (
    <div className="form-field">
      <label>{label}</label>
      <div className={unit ? 'input-with-unit' : ''}>
        <input
          type={type}
          value={displayValue}
          placeholder={showPlaceholder ? PLACEHOLDER : `Enter ${label.toLowerCase()}...`}
          onChange={(e) => dispatch(updateField({ field, value: e.target.value }))}
        />
        {unit && <span className="unit">{unit}</span>}
      </div>
    </div>
  );
}

function SectionHeader({ number, title }) {
  return (
    <div className="section-header">
      <span className="section-number">{number}</span>
      <h3>{title}</h3>
    </div>
  );
}

export default function ComplaintForm() {
  const dispatch = useDispatch();
  const save = useSelector((state) => state.complaint.save);
  const status = useSelector((state) => state.complaint.status);

  const severityOptions = [
    { value: 'critical', label: 'Critical' },
    { value: 'major', label: 'Major' },
    { value: 'minor', label: 'Minor' },
    { value: 'low', label: 'Low' },
  ];

  const priorityOptions = [
    { value: 'urgent', label: 'Urgent' },
    { value: 'high', label: 'High' },
    { value: 'medium', label: 'Medium' },
    { value: 'low', label: 'Low' },
  ];

  return (
    <div className="complaint-form-panel">
      <div className="panel-header">
        <div>
          <h1>Log Customer Complaint</h1>
          <p className="subtitle">API &amp; FDF Quality Assurance Module</p>
        </div>
        <span className={`status-badge ${status}`}>
          {status === 'pending_triage' ? 'Pending Triage' : status.replace(/_/g, ' ')}
        </span>
      </div>

      <div className="form-sections">
        <section>
          <SectionHeader number="1" title="ORIGIN & CUSTOMER DETAILS" />
          <div className="form-grid">
            <FormField label="Complaint Source" field="complaint_source" />
            <FormField label="Customer Name" field="customer_name" />
          </div>
        </section>

        <section>
          <SectionHeader number="2" title="PRODUCT & BATCH IDENTIFICATION" />
          <div className="form-grid">
            <FormField label="Product Name" field="product_name" />
            <FormField label="Product Strength/Grade" field="product_strength" />
            <FormField label="Batch/Lot Number" field="batch_lot_number" />
            <FormField label="Manufacturing Date" field="manufacturing_date" type="date" />
            <FormField label="Expiry Date" field="expiry_date" type="date" />
            <FormField label="Quantity Affected" field="quantity_affected" type="number" unit="kg" />
          </div>
        </section>

        <section>
          <SectionHeader number="3" title="COMPLAINT DETAILS" />
          <div className="form-grid">
            <FormField label="Complaint Type" field="complaint_type" />
            <FormField label="Complaint Date" field="complaint_date" type="date" />
            <FormField label="Detailed Complaint Description" field="description" type="textarea" rows={5} />
          </div>
        </section>

        <section>
          <SectionHeader number="4" title="INITIAL ASSESSMENT & PRIORITY" />
          <div className="form-grid">
            <FormField label="Initial Severity" field="initial_severity" type="select" options={severityOptions} />
            <FormField label="Priority" field="priority" type="select" options={priorityOptions} />
          </div>
        </section>
      </div>

      <div className="form-actions">
        <button className="btn btn-secondary" onClick={() => dispatch(resetForm())}>
          Reset Form
        </button>
        <button
          className="btn btn-primary"
          onClick={() => dispatch(saveComplaintAction())}
          disabled={save.loading}
        >
          {save.loading ? 'Saving...' : 'Save Complaint'}
        </button>
      </div>

      {save.success && (
        <div className="success-banner">Complaint saved successfully!</div>
      )}
      {save.error && (
        <div className="error-banner">{save.error}</div>
      )}
    </div>
  );
}
