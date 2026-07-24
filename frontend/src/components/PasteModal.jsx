import { useState } from 'react';
import { useDispatch } from 'react-redux';
import { extractText, setShowPasteModal } from '../store/complaintSlice';

export default function PasteModal() {
  const dispatch = useDispatch();
  const [text, setText] = useState('');

  const handleSubmit = () => {
    if (text.trim()) {
      dispatch(extractText(text));
    }
  };

  return (
    <div className="modal-overlay" onClick={() => dispatch(setShowPasteModal(false))}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>Paste Complaint Text / Email</h3>
          <button className="modal-close" onClick={() => dispatch(setShowPasteModal(false))}>
            &times;
          </button>
        </div>
        <textarea
          className="paste-textarea"
          rows={12}
          placeholder="Paste the full complaint email or text here..."
          value={text}
          onChange={(e) => setText(e.target.value)}
        />
        <div className="modal-actions">
          <button className="btn btn-secondary" onClick={() => dispatch(setShowPasteModal(false))}>
            Cancel
          </button>
          <button className="btn btn-primary" onClick={handleSubmit} disabled={!text.trim()}>
            Extract Details
          </button>
        </div>
      </div>
    </div>
  );
}
