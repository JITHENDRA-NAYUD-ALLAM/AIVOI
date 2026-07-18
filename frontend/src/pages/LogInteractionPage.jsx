import { useDispatch, useSelector } from 'react-redux';
import {
  Box,
  Typography,
  Paper,
  Button,
  Divider,
  Snackbar,
  Alert,
  CircularProgress,
} from '@mui/material';
import SaveIcon from '@mui/icons-material/Save';
import RefreshIcon from '@mui/icons-material/Refresh';
import InteractionDetails from '../components/InteractionDetails';
import MaterialsSamples from '../components/MaterialsSamples';
import SentimentSection from '../components/SentimentSection';
import OutcomeActions from '../components/OutcomeActions';
import AIAssistantPanel from '../components/AIAssistantPanel';
import { saveInteraction, resetForm } from '../store/interactionSlice';
import { clearChat } from '../store/chatSlice';

export default function LogInteractionPage() {
  const dispatch = useDispatch();
  const { saving, saveSuccess, error, currentInteractionId } = useSelector(
    (state) => state.interaction
  );

  const handleSave = () => {
    dispatch(saveInteraction());
  };

  const handleReset = () => {
    dispatch(resetForm());
    dispatch(clearChat());
  };

  return (
    <Box sx={{ p: { xs: 2, md: 3 }, maxWidth: 1400, mx: 'auto' }}>
      <Box
        sx={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          mb: 3,
        }}
      >
        <Typography variant="h5" sx={{ fontWeight: 600 }}>
          Log HCP Interaction
        </Typography>
        <Box sx={{ display: 'flex', gap: 1 }}>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={handleReset}
            size="small"
          >
            Reset
          </Button>
          <Button
            variant="contained"
            startIcon={saving ? <CircularProgress size={16} color="inherit" /> : <SaveIcon />}
            onClick={handleSave}
            disabled={saving}
            size="small"
          >
            {currentInteractionId ? 'Update' : 'Save'} Interaction
          </Button>
        </Box>
      </Box>

      <Box
        sx={{
          display: 'flex',
          flexDirection: { xs: 'column', lg: 'row' },
          gap: 3,
          alignItems: 'stretch',
        }}
      >
        <Paper
          elevation={0}
          sx={{
            flex: { lg: '1 1 65%' },
            p: 3,
            border: '1px solid #e0e0e0',
            borderRadius: 2,
          }}
        >
          <InteractionDetails />

          <Divider sx={{ my: 3 }} />

          <MaterialsSamples />

          <Divider sx={{ my: 3 }} />

          <SentimentSection />

          <Divider sx={{ my: 3 }} />

          <OutcomeActions />
        </Paper>

        <Box
          sx={{
            flex: { lg: '0 0 350px' },
            minHeight: { xs: 500, lg: 'auto' },
          }}
        >
          <AIAssistantPanel />
        </Box>
      </Box>

      <Snackbar
        open={saveSuccess}
        autoHideDuration={4000}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert severity="success" variant="filled">
          Interaction {currentInteractionId ? 'updated' : 'saved'} successfully!
        </Alert>
      </Snackbar>

      <Snackbar
        open={!!error}
        autoHideDuration={6000}
        anchorOrigin={{ vertical: 'bottom', horizontal: 'center' }}
      >
        <Alert severity="error" variant="filled">
          {error || 'An error occurred'}
        </Alert>
      </Snackbar>
    </Box>
  );
}
