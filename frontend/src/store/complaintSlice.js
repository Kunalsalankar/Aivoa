import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import {
  extractFromDocument,
  extractFromText,
  saveComplaint,
  sendChatMessage,
  checkDuplicates,
} from '../services/api';

const initialFormState = {
  complaint_source: '',
  customer_name: '',
  product_name: '',
  product_strength: '',
  batch_lot_number: '',
  manufacturing_date: '',
  expiry_date: '',
  quantity_affected: '',
  quantity_unit: 'kg',
  complaint_type: '',
  complaint_date: '',
  description: '',
  initial_severity: '',
  priority: '',
};

const initialState = {
  form: { ...initialFormState },
  status: 'pending_triage',
  savedComplaintId: null,
  extraction: {
    loading: false,
    progress: 0,
    error: null,
    confidence: 0,
  },
  aiAnalysis: {
    risk_classification: '',
    root_cause_recommendation: '',
    capa_recommendation: '',
    summary: '',
    completeness_score: null,
    completeness_gaps: [],
    duplicate_matches: [],
  },
  chat: {
    messages: [
      {
        role: 'assistant',
        content:
          'Upload a complaint document or paste text above. I will automatically extract the details and populate the form for you.',
      },
    ],
    loading: false,
  },
  save: { loading: false, success: false, error: null },
  showPasteModal: false,
  activeTab: 'form',
};

export const extractDocument = createAsyncThunk(
  'complaint/extractDocument',
  async ({ file, onProgress }, { rejectWithValue }) => {
    try {
      return await extractFromDocument(file, onProgress);
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || err.message);
    }
  }
);

export const extractText = createAsyncThunk(
  'complaint/extractText',
  async (text, { rejectWithValue }) => {
    try {
      return await extractFromText(text);
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || err.message);
    }
  }
);

export const saveComplaintAction = createAsyncThunk(
  'complaint/save',
  async (_, { getState, rejectWithValue }) => {
    try {
      const { form, aiAnalysis } = getState().complaint;
      const payload = {
        ...form,
        quantity_affected: form.quantity_affected ? parseFloat(form.quantity_affected) : null,
        manufacturing_date: form.manufacturing_date || null,
        expiry_date: form.expiry_date || null,
        complaint_date: form.complaint_date || null,
        ai_risk_classification: aiAnalysis.risk_classification || null,
        ai_root_cause: aiAnalysis.root_cause_recommendation || null,
        ai_capa_recommendation: aiAnalysis.capa_recommendation || null,
        ai_summary: aiAnalysis.summary || null,
        ai_completeness_score: aiAnalysis.completeness_score ?? null,
        ai_completeness_gaps: aiAnalysis.completeness_gaps?.length
          ? aiAnalysis.completeness_gaps
          : null,
      };
      return await saveComplaint(payload);
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || err.message);
    }
  }
);

export const chatAction = createAsyncThunk(
  'complaint/chat',
  async (message, { getState, rejectWithValue }) => {
    try {
      const { form, savedComplaintId } = getState().complaint;
      return await sendChatMessage(message, form, savedComplaintId);
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || err.message);
    }
  }
);

const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    updateField: (state, action) => {
      const { field, value } = action.payload;
      state.form[field] = value;
    },
    resetForm: () => ({ ...initialState }),
    setShowPasteModal: (state, action) => {
      state.showPasteModal = action.payload;
    },
    setActiveTab: (state, action) => {
      state.activeTab = action.payload;
    },
    setExtractionProgress: (state, action) => {
      state.extraction.progress = action.payload;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(extractDocument.pending, (state) => {
        state.extraction.loading = true;
        state.extraction.progress = 5;
        state.extraction.error = null;
      })
      .addCase(extractDocument.fulfilled, (state, action) => {
        state.extraction.loading = false;
        state.extraction.progress = 100;
        state.extraction.confidence = action.payload.extracted_data.confidence;
        const extracted = action.payload.extracted_data;
        Object.keys(state.form).forEach((key) => {
          if (extracted[key] != null && extracted[key] !== '') {
            state.form[key] = String(extracted[key]);
          }
        });
        state.aiAnalysis = action.payload.ai_analysis;
        state.chat.messages.push({
          role: 'assistant',
          content: `I've extracted complaint details with ${Math.round(extracted.confidence * 100)}% confidence. Please review the form fields and make any necessary corrections before saving.`,
        });
      })
      .addCase(extractDocument.rejected, (state, action) => {
        state.extraction.loading = false;
        state.extraction.progress = 0;
        state.extraction.error = action.payload;
      })
      .addCase(extractText.pending, (state) => {
        state.extraction.loading = true;
        state.extraction.progress = 10;
        state.extraction.error = null;
        state.showPasteModal = false;
      })
      .addCase(extractText.fulfilled, (state, action) => {
        state.extraction.loading = false;
        state.extraction.progress = 100;
        state.extraction.confidence = action.payload.extracted_data.confidence;
        const extracted = action.payload.extracted_data;
        Object.keys(state.form).forEach((key) => {
          if (extracted[key] != null && extracted[key] !== '') {
            state.form[key] = String(extracted[key]);
          }
        });
        state.aiAnalysis = action.payload.ai_analysis;
        state.chat.messages.push({
          role: 'assistant',
          content: `Text analyzed successfully. Extracted fields have been populated in the form. Completeness score: ${action.payload.ai_analysis.completeness_score}%.`,
        });
      })
      .addCase(extractText.rejected, (state, action) => {
        state.extraction.loading = false;
        state.extraction.progress = 0;
        state.extraction.error = action.payload;
      })
      .addCase(saveComplaintAction.pending, (state) => {
        state.save.loading = true;
        state.save.error = null;
      })
      .addCase(saveComplaintAction.fulfilled, (state, action) => {
        state.save.loading = false;
        state.save.success = true;
        state.savedComplaintId = action.payload.id;
        state.status = action.payload.status;
        state.chat.messages.push({
          role: 'assistant',
          content: `Complaint saved successfully as ${action.payload.complaint_number}. Status: Pending Triage.`,
        });
      })
      .addCase(saveComplaintAction.rejected, (state, action) => {
        state.save.loading = false;
        state.save.error = action.payload;
      })
      .addCase(chatAction.pending, (state, action) => {
        state.chat.loading = true;
        state.chat.messages.push({ role: 'user', content: action.meta.arg });
      })
      .addCase(chatAction.fulfilled, (state, action) => {
        state.chat.loading = false;
        state.chat.messages.push({ role: 'assistant', content: action.payload.reply });
      })
      .addCase(chatAction.rejected, (state, action) => {
        state.chat.loading = false;
        state.chat.messages.push({
          role: 'assistant',
          content: `Sorry, I encountered an error: ${action.payload}`,
        });
      });
  },
});

export const { updateField, resetForm, setShowPasteModal, setActiveTab, setExtractionProgress } =
  complaintSlice.actions;
export default complaintSlice.reducer;
