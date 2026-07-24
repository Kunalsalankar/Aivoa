import { useCallback, useRef, useEffect } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { useDropzone } from 'react-dropzone';
import {
  extractDocument,
  extractText,
  chatAction,
  setShowPasteModal,
  setExtractionProgress,
} from '../store/complaintSlice';
import AIAnalysisPanel from './AIAnalysisPanel';
import PasteModal from './PasteModal';

export default function AIAssistant() {
  const dispatch = useDispatch();
  const chatEndRef = useRef(null);
  const chatInputRef = useRef(null);

  const extraction = useSelector((state) => state.complaint.extraction);
  const chat = useSelector((state) => state.complaint.chat);
  const showPasteModal = useSelector((state) => state.complaint.showPasteModal);

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [chat.messages]);

  useEffect(() => {
    if (extraction.loading && extraction.progress < 90) {
      const timer = setInterval(() => {
        dispatch(setExtractionProgress(Math.min(extraction.progress + 8, 90)));
      }, 2000);
      return () => clearInterval(timer);
    }
  }, [extraction.loading, extraction.progress, dispatch]);

  const onDrop = useCallback(
    (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        dispatch(
          extractDocument({
            file: acceptedFiles[0],
            onProgress: (p) => dispatch(setExtractionProgress(p)),
          })
        );
      }
    },
    [dispatch]
  );

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
      'message/rfc822': ['.eml'],
    },
    maxSize: 10 * 1024 * 1024,
    multiple: false,
  });

  const handleChatSubmit = (e) => {
    e.preventDefault();
    const message = chatInputRef.current.value.trim();
    if (message && !chat.loading) {
      dispatch(chatAction(message));
      chatInputRef.current.value = '';
    }
  };

  return (
    <div className="ai-assistant-panel">
      <div className="panel-header">
        <h2>
          AI Complaint Intake Assistant
          <span className="beta-badge">BETA</span>
        </h2>
      </div>

      <div
        {...getRootProps()}
        className={`dropzone ${isDragActive ? 'active' : ''} ${extraction.loading ? 'disabled' : ''}`}
      >
        <input {...getInputProps()} disabled={extraction.loading} />
        <div className="dropzone-content">
          <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
            <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4M17 8l-5-5-5 5M12 3v12" />
          </svg>
          <p>Drag &amp; drop complaint document here or click to browse</p>
        </div>
      </div>

      <button
        className="btn btn-outline paste-btn"
        onClick={() => dispatch(setShowPasteModal(true))}
        disabled={extraction.loading}
      >
        Paste Complaint Text / Email
      </button>

      <div className="format-info">
        Supported formats: PDF, DOCX, TXT, EML. Max file size: 10MB
      </div>

      {extraction.loading && (
        <div className="extraction-progress">
          <div className="progress-header">
            <span>EXTRACTION PROGRESS</span>
            <span>{extraction.progress}%</span>
          </div>
          <div className="progress-bar">
            <div className="progress-fill" style={{ width: `${extraction.progress}%` }} />
          </div>
          <p className="progress-message">
            Analyzing document content and extracting key details... Please wait, this may take a few moments.
          </p>
        </div>
      )}

      {extraction.error && (
        <div className="error-banner">{extraction.error}</div>
      )}

      <AIAnalysisPanel />

      <div className="chat-container">
        <div className="chat-messages">
          {chat.messages.map((msg, i) => (
            <div key={i} className={`chat-message ${msg.role}`}>
              {msg.role === 'assistant' && (
                <div className="chat-avatar">
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M12 2a2 2 0 012 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 017 7h1a1 1 0 011 1v3a1 1 0 01-1 1h-1v1a2 2 0 01-2 2H5a2 2 0 01-2-2v-1H2a1 1 0 01-1-1v-3a1 1 0 011-1h1a7 7 0 017-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 012-2z" />
                  </svg>
                </div>
              )}
              <div className="chat-bubble">{msg.content}</div>
            </div>
          ))}
          {chat.loading && (
            <div className="chat-message assistant">
              <div className="chat-avatar">...</div>
              <div className="chat-bubble typing">Thinking...</div>
            </div>
          )}
          <div ref={chatEndRef} />
        </div>

        <form className="chat-input-form" onSubmit={handleChatSubmit}>
          <input
            ref={chatInputRef}
            type="text"
            placeholder="Ask me anything about this complaint..."
            disabled={chat.loading}
          />
          <button type="submit" disabled={chat.loading} className="chat-send-btn">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor">
              <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z" />
            </svg>
          </button>
        </form>

        <p className="disclaimer">AI responses may contain errors. Please verify information.</p>
      </div>

      {showPasteModal && <PasteModal />}
    </div>
  );
}
