import { useState } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Box,
  Typography,
  TextField,
  Grid,
  Link,
  Button,
  CircularProgress,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import AutoAwesomeIcon from '@mui/icons-material/AutoAwesome';
import { updateFormField, generateFollowUps } from '../store/interactionSlice';

export default function OutcomeActions() {
  const dispatch = useDispatch();
  const { form } = useSelector((state) => state.interaction);
  const [generating, setGenerating] = useState(false);

  const handleGenerateFollowUps = async () => {
    setGenerating(true);
    await dispatch(generateFollowUps());
    setGenerating(false);
  };

  const handleAddFollowup = (action) => {
    const current = form.follow_up_actions || '';
    const updated = current ? `${current}\n${action}` : action;
    dispatch(updateFormField({ field: 'follow_up_actions', value: updated }));
  };

  return (
    <Box>
      <Grid container spacing={2}>
        <Grid item xs={12}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            Outcomes
          </Typography>
          <TextField
            multiline
            rows={2}
            placeholder="Key outcomes or agreements..."
            value={form.outcomes}
            onChange={(e) =>
              dispatch(updateFormField({ field: 'outcomes', value: e.target.value }))
            }
          />
        </Grid>

        <Grid item xs={12}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            Follow-up Actions
          </Typography>
          <TextField
            multiline
            rows={2}
            placeholder="Enter next steps or tasks..."
            value={form.follow_up_actions}
            onChange={(e) =>
              dispatch(updateFormField({ field: 'follow_up_actions', value: e.target.value }))
            }
          />
        </Grid>

        <Grid item xs={12}>
          <Box sx={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', mb: 1 }}>
            <Typography variant="body2" sx={{ fontWeight: 500 }}>
              AI Suggested Follow-ups
            </Typography>
            <Button
              size="small"
              startIcon={generating ? <CircularProgress size={14} /> : <AutoAwesomeIcon />}
              onClick={handleGenerateFollowUps}
              disabled={generating}
            >
              Generate
            </Button>
          </Box>
          <Box sx={{ display: 'flex', flexDirection: 'column', gap: 0.5 }}>
            {form.ai_suggested_followups && form.ai_suggested_followups.length > 0 ? (
              form.ai_suggested_followups.map((action, index) => (
                <Link
                  key={index}
                  component="button"
                  variant="body2"
                  onClick={() => handleAddFollowup(action)}
                  sx={{
                    display: 'flex',
                    alignItems: 'center',
                    gap: 0.5,
                    textAlign: 'left',
                    cursor: 'pointer',
                    color: 'primary.main',
                    textDecoration: 'none',
                    '&:hover': { textDecoration: 'underline' },
                  }}
                >
                  <AddIcon sx={{ fontSize: 16 }} />
                  {action}
                </Link>
              ))
            ) : (
              <Typography variant="body2" color="text.disabled">
                Click Generate to get AI-suggested follow-up actions
              </Typography>
            )}
          </Box>
        </Grid>
      </Grid>
    </Box>
  );
}
