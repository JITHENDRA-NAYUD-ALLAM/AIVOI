import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Box,
  Typography,
  Button,
  TextField,
  Dialog,
  DialogTitle,
  DialogContent,
  DialogActions,
  Chip,
  Stack,
} from '@mui/material';
import MicIcon from '@mui/icons-material/GraphicEq';
import { addMaterial, addSample, summarizeVoiceNote } from '../store/interactionSlice';

export default function MaterialsSamples() {
  const dispatch = useDispatch();
  const { materials, samples } = useSelector((state) => state.interaction);
  const [materialDialog, setMaterialDialog] = useState(false);
  const [sampleDialog, setSampleDialog] = useState(false);
  const [voiceDialog, setVoiceDialog] = useState(false);
  const [materialInput, setMaterialInput] = useState('');
  const [sampleInput, setSampleInput] = useState('');
  const [voiceTranscript, setVoiceTranscript] = useState('');
  const [summarizing, setSummarizing] = useState(false);

  const handleAddMaterial = () => {
    if (materialInput.trim()) {
      dispatch(addMaterial(materialInput.trim()));
      setMaterialInput('');
      setMaterialDialog(false);
    }
  };

  const handleAddSample = () => {
    if (sampleInput.trim()) {
      dispatch(addSample(sampleInput.trim()));
      setSampleInput('');
      setSampleDialog(false);
    }
  };

  const handleVoiceSummarize = async () => {
    if (voiceTranscript.trim()) {
      setSummarizing(true);
      await dispatch(summarizeVoiceNote(voiceTranscript.trim()));
      setSummarizing(false);
      setVoiceDialog(false);
      setVoiceTranscript('');
    }
  };

  return (
    <Box>
      <Box
        sx={{
          display: 'flex',
          alignItems: 'center',
          gap: 1,
          p: 1.5,
          border: '1px solid #e0e0e0',
          borderRadius: 1,
          mb: 2,
          cursor: 'pointer',
          '&:hover': { bgcolor: '#fafafa' },
        }}
        onClick={() => setVoiceDialog(true)}
      >
        <MicIcon sx={{ color: 'primary.main', fontSize: 20 }} />
        <Typography variant="body2" color="text.secondary">
          Summarize from Voice Note (Requires Consent)
        </Typography>
      </Box>

      <Box sx={{ mb: 2 }}>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
          <Typography variant="body2" sx={{ fontWeight: 500 }}>
            Materials Shared
          </Typography>
          <Button size="small" variant="text" onClick={() => setMaterialDialog(true)}>
            Search/Add
          </Button>
        </Box>
        {materials.length > 0 ? (
          <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
            {materials.map((m, i) => (
              <Chip key={i} label={m} size="small" />
            ))}
          </Stack>
        ) : (
          <Typography variant="body2" color="text.disabled">
            No materials added
          </Typography>
        )}
      </Box>

      <Box>
        <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
          <Typography variant="body2" sx={{ fontWeight: 500 }}>
            Samples Distributed
          </Typography>
          <Button size="small" variant="text" onClick={() => setSampleDialog(true)}>
            Add Sample
          </Button>
        </Box>
        {samples.length > 0 ? (
          <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap>
            {samples.map((s, i) => (
              <Chip key={i} label={s} size="small" color="primary" variant="outlined" />
            ))}
          </Stack>
        ) : (
          <Typography variant="body2" color="text.disabled">
            No samples added
          </Typography>
        )}
      </Box>

      <Dialog open={materialDialog} onClose={() => setMaterialDialog(false)} maxWidth="xs" fullWidth>
        <DialogTitle>Add Material</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            fullWidth
            placeholder="Enter material name..."
            value={materialInput}
            onChange={(e) => setMaterialInput(e.target.value)}
            sx={{ mt: 1 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setMaterialDialog(false)}>Cancel</Button>
          <Button variant="contained" onClick={handleAddMaterial}>Add</Button>
        </DialogActions>
      </Dialog>

      <Dialog open={sampleDialog} onClose={() => setSampleDialog(false)} maxWidth="xs" fullWidth>
        <DialogTitle>Add Sample</DialogTitle>
        <DialogContent>
          <TextField
            autoFocus
            fullWidth
            placeholder="Enter sample name..."
            value={sampleInput}
            onChange={(e) => setSampleInput(e.target.value)}
            sx={{ mt: 1 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setSampleDialog(false)}>Cancel</Button>
          <Button variant="contained" onClick={handleAddSample}>Add</Button>
        </DialogActions>
      </Dialog>

      <Dialog open={voiceDialog} onClose={() => setVoiceDialog(false)} maxWidth="sm" fullWidth>
        <DialogTitle>Summarize from Voice Note</DialogTitle>
        <DialogContent>
          <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
            Paste the voice note transcript below. AI will extract key interaction details.
          </Typography>
          <TextField
            autoFocus
            fullWidth
            multiline
            rows={6}
            placeholder="Paste voice note transcript here..."
            value={voiceTranscript}
            onChange={(e) => setVoiceTranscript(e.target.value)}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setVoiceDialog(false)}>Cancel</Button>
          <Button variant="contained" onClick={handleVoiceSummarize} disabled={summarizing}>
            {summarizing ? 'Summarizing...' : 'Summarize'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
