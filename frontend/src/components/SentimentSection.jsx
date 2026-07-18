import { useDispatch, useSelector } from 'react-redux';
import {
  Box,
  Typography,
  RadioGroup,
  FormControlLabel,
  Radio,
} from '@mui/material';
import SentimentSatisfiedAltIcon from '@mui/icons-material/SentimentSatisfiedAlt';
import SentimentNeutralIcon from '@mui/icons-material/SentimentNeutral';
import SentimentDissatisfiedIcon from '@mui/icons-material/SentimentDissatisfied';
import { updateFormField } from '../store/interactionSlice';

const SENTIMENTS = [
  { value: 'Positive', label: 'Positive', icon: SentimentSatisfiedAltIcon, color: '#4caf50' },
  { value: 'Neutral', label: 'Neutral', icon: SentimentNeutralIcon, color: '#ff9800' },
  { value: 'Negative', label: 'Negative', icon: SentimentDissatisfiedIcon, color: '#f44336' },
];

export default function SentimentSection() {
  const dispatch = useDispatch();
  const sentiment = useSelector((state) => state.interaction.form.sentiment);

  return (
    <Box>
      <Typography variant="body2" sx={{ mb: 1.5, fontWeight: 500 }}>
        Observed/Inferred HCP Sentiment
      </Typography>
      <RadioGroup
        row
        value={sentiment}
        onChange={(e) => dispatch(updateFormField({ field: 'sentiment', value: e.target.value }))}
        sx={{ gap: 2 }}
      >
        {SENTIMENTS.map(({ value, label, icon: Icon, color }) => (
          <FormControlLabel
            key={value}
            value={value}
            control={<Radio size="small" />}
            label={
              <Box sx={{ display: 'flex', alignItems: 'center', gap: 0.5 }}>
                <Icon sx={{ fontSize: 20, color: sentiment === value ? color : '#999' }} />
                <Typography variant="body2">{label}</Typography>
              </Box>
            }
          />
        ))}
      </RadioGroup>
    </Box>
  );
}
