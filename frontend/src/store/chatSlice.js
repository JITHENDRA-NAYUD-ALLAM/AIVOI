import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import { chatApi } from '../api/api';
import { updateFormFromAI, setSuggestedFollowups, loadInteraction } from './interactionSlice';

export const sendChatMessage = createAsyncThunk(
  'chat/sendMessage',
  async (message, { getState, dispatch }) => {
    const { chat } = getState();
    const { form, currentInteractionId } = getState().interaction;

    const response = await chatApi.sendMessage({
      message,
      interaction_id: currentInteractionId,
      current_form: form,
      history: chat.messages.map((m) => ({ role: m.role, content: m.content })),
    });

    const data = response.data;

    if (data.form_updates) {
      dispatch(updateFormFromAI(data.form_updates));
    }
    if (data.suggested_followups) {
      dispatch(setSuggestedFollowups(data.suggested_followups));
    }
    if (data.interaction) {
      dispatch(loadInteraction(data.interaction));
    }

    return data;
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    messages: [
      {
        role: 'assistant',
        content:
          "Log interaction details here (e.g., 'Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure') or ask for help.",
      },
    ],
    loading: false,
    error: null,
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload });
    },
    clearChat: (state) => {
      state.messages = [
        {
          role: 'assistant',
          content:
            "Log interaction details here (e.g., 'Met Dr. Smith, discussed Product X efficacy, positive sentiment, shared brochure') or ask for help.",
        },
      ];
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.messages.push({
          role: 'assistant',
          content: action.payload.reply,
          tool_used: action.payload.tool_used,
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
        state.messages.push({
          role: 'assistant',
          content: 'Sorry, I encountered an error processing your request. Please try again.',
        });
      });
  },
});

export const { addUserMessage, clearChat } = chatSlice.actions;
export default chatSlice.reducer;
