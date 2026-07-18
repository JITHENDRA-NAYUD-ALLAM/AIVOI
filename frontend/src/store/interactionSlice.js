import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import dayjs from 'dayjs';
import { interactionApi, hcpApi, chatApi } from '../api/api';

const initialFormState = {
  hcp_id: null,
  hcp_name: '',
  interaction_type: 'Meeting',
  interaction_date: dayjs().format('YYYY-MM-DD'),
  interaction_time: dayjs().format('HH:mm'),
  attendees: '',
  topics_discussed: '',
  materials_shared: '',
  samples_distributed: '',
  sentiment: 'Positive',
  outcomes: '',
  follow_up_actions: '',
  ai_suggested_followups: [],
  voice_note_summary: '',
};

export const fetchHcps = createAsyncThunk('interaction/fetchHcps', async (search) => {
  const response = await hcpApi.search(search || '');
  return response.data;
});

export const saveInteraction = createAsyncThunk(
  'interaction/save',
  async (_, { getState }) => {
    const { form, currentInteractionId } = getState().interaction;
    const payload = {
      hcp_id: form.hcp_id,
      hcp_name: form.hcp_name,
      interaction_type: form.interaction_type,
      interaction_date: `${form.interaction_date}T${form.interaction_time}:00`,
      attendees: form.attendees,
      topics_discussed: form.topics_discussed,
      materials_shared: form.materials_shared,
      samples_distributed: form.samples_distributed,
      sentiment: form.sentiment,
      outcomes: form.outcomes,
      follow_up_actions: form.follow_up_actions,
      ai_suggested_followups: JSON.stringify(form.ai_suggested_followups),
      voice_note_summary: form.voice_note_summary,
    };

    if (currentInteractionId) {
      const response = await interactionApi.update(currentInteractionId, payload);
      return response.data;
    }
    const response = await interactionApi.create(payload);
    return response.data;
  }
);

export const generateFollowUps = createAsyncThunk(
  'interaction/generateFollowUps',
  async (_, { getState }) => {
    const { form, currentInteractionId } = getState().interaction;
    const response = await chatApi.sendMessage({
      message: 'Generate follow-up actions for this interaction',
      interaction_id: currentInteractionId,
      current_form: form,
    });
    return response.data;
  }
);

export const summarizeVoiceNote = createAsyncThunk(
  'interaction/summarizeVoice',
  async (transcript, { getState }) => {
    const { currentInteractionId } = getState().interaction;
    const response = await chatApi.summarizeVoice({
      transcript,
      interaction_id: currentInteractionId,
    });
    return response.data;
  }
);

const interactionSlice = createSlice({
  name: 'interaction',
  initialState: {
    form: { ...initialFormState },
    hcps: [],
    hcpSearchLoading: false,
    currentInteractionId: null,
    saving: false,
    saveSuccess: false,
    error: null,
    materials: [],
    samples: [],
  },
  reducers: {
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.form[field] = value;
    },
    updateFormFromAI: (state, action) => {
      const updates = action.payload;
      Object.keys(updates).forEach((key) => {
        if (updates[key] !== null && updates[key] !== undefined) {
          if (key === 'interaction_date' && updates[key]) {
            const date = dayjs(updates[key]);
            state.form.interaction_date = date.format('YYYY-MM-DD');
            state.form.interaction_time = date.format('HH:mm');
          } else if (key === 'ai_suggested_followups') {
            try {
              state.form.ai_suggested_followups =
                typeof updates[key] === 'string'
                  ? JSON.parse(updates[key])
                  : updates[key];
            } catch {
              state.form.ai_suggested_followups = [updates[key]];
            }
          } else if (key in state.form) {
            state.form[key] = updates[key];
          }
        }
      });
    },
    setSuggestedFollowups: (state, action) => {
      state.form.ai_suggested_followups = action.payload;
    },
    addMaterial: (state, action) => {
      state.materials.push(action.payload);
      state.form.materials_shared = state.materials.join(', ');
    },
    addSample: (state, action) => {
      state.samples.push(action.payload);
      state.form.samples_distributed = state.samples.join(', ');
    },
    setCurrentInteractionId: (state, action) => {
      state.currentInteractionId = action.payload;
    },
    resetForm: (state) => {
      state.form = { ...initialFormState };
      state.currentInteractionId = null;
      state.materials = [];
      state.samples = [];
      state.saveSuccess = false;
      state.error = null;
    },
    loadInteraction: (state, action) => {
      const data = action.payload;
      if (data.id) state.currentInteractionId = data.id;
      if (data.hcp_id !== undefined) state.form.hcp_id = data.hcp_id;
      if (data.hcp_name) state.form.hcp_name = data.hcp_name;
      if (data.interaction_type) state.form.interaction_type = data.interaction_type;
      if (data.interaction_date) {
        state.form.interaction_date = dayjs(data.interaction_date).format('YYYY-MM-DD');
        state.form.interaction_time = dayjs(data.interaction_date).format('HH:mm');
      }
      if (data.attendees !== undefined) state.form.attendees = data.attendees || '';
      if (data.topics_discussed !== undefined) state.form.topics_discussed = data.topics_discussed || '';
      if (data.materials_shared !== undefined) state.form.materials_shared = data.materials_shared || '';
      if (data.samples_distributed !== undefined) state.form.samples_distributed = data.samples_distributed || '';
      if (data.sentiment) state.form.sentiment = data.sentiment;
      if (data.outcomes !== undefined) state.form.outcomes = data.outcomes || '';
      if (data.follow_up_actions !== undefined) state.form.follow_up_actions = data.follow_up_actions || '';
      if (data.ai_suggested_followups) {
        try {
          state.form.ai_suggested_followups =
            typeof data.ai_suggested_followups === 'string'
              ? JSON.parse(data.ai_suggested_followups)
              : data.ai_suggested_followups;
        } catch {
          state.form.ai_suggested_followups = [];
        }
      }
      if (data.voice_note_summary) state.form.voice_note_summary = data.voice_note_summary;
      if (data.materials_shared) {
        state.materials = data.materials_shared.split(', ').filter(Boolean);
      }
      if (data.samples_distributed) {
        state.samples = data.samples_distributed.split(', ').filter(Boolean);
      }
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchHcps.pending, (state) => {
        state.hcpSearchLoading = true;
      })
      .addCase(fetchHcps.fulfilled, (state, action) => {
        state.hcpSearchLoading = false;
        state.hcps = action.payload;
      })
      .addCase(fetchHcps.rejected, (state) => {
        state.hcpSearchLoading = false;
      })
      .addCase(saveInteraction.pending, (state) => {
        state.saving = true;
        state.error = null;
      })
      .addCase(saveInteraction.fulfilled, (state, action) => {
        state.saving = false;
        state.saveSuccess = true;
        state.currentInteractionId = action.payload.id;
      })
      .addCase(saveInteraction.rejected, (state, action) => {
        state.saving = false;
        state.error = action.error.message;
      })
      .addCase(generateFollowUps.fulfilled, (state, action) => {
        if (action.payload.suggested_followups) {
          state.form.ai_suggested_followups = action.payload.suggested_followups;
        }
      })
      .addCase(summarizeVoiceNote.fulfilled, (state, action) => {
        const fields = action.payload.extracted_fields || {};
        if (fields.topics_discussed) state.form.topics_discussed = fields.topics_discussed;
        if (fields.outcomes) state.form.outcomes = fields.outcomes;
        if (fields.follow_up_actions) state.form.follow_up_actions = fields.follow_up_actions;
        if (fields.sentiment) state.form.sentiment = fields.sentiment;
        if (fields.hcp_name) state.form.hcp_name = fields.hcp_name;
        if (fields.materials_shared) state.form.materials_shared = fields.materials_shared;
        if (fields.samples_distributed) state.form.samples_distributed = fields.samples_distributed;
        state.form.voice_note_summary = action.payload.summary;
      });
  },
});

export const {
  updateFormField,
  updateFormFromAI,
  setSuggestedFollowups,
  addMaterial,
  addSample,
  setCurrentInteractionId,
  resetForm,
  loadInteraction,
} = interactionSlice.actions;

export default interactionSlice.reducer;
