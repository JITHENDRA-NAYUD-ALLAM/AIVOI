import { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  Box,
  Typography,
  TextField,
  MenuItem,
  Grid,
  Autocomplete,
  CircularProgress,
} from '@mui/material';
import { DatePicker } from '@mui/x-date-pickers/DatePicker';
import { TimePicker } from '@mui/x-date-pickers/TimePicker';
import dayjs from 'dayjs';
import { updateFormField, fetchHcps } from '../store/interactionSlice';

const INTERACTION_TYPES = ['Meeting', 'Call', 'Email', 'Conference', 'Webinar'];

export default function InteractionDetails() {
  const dispatch = useDispatch();
  const { form, hcps, hcpSearchLoading } = useSelector((state) => state.interaction);
  const [searchInput, setSearchInput] = useState('');

  useEffect(() => {
    const timer = setTimeout(() => {
      if (searchInput.length >= 1) {
        dispatch(fetchHcps(searchInput));
      }
    }, 300);
    return () => clearTimeout(timer);
  }, [searchInput, dispatch]);

  useEffect(() => {
    dispatch(fetchHcps(''));
  }, [dispatch]);

  const handleFieldChange = (field, value) => {
    dispatch(updateFormField({ field, value }));
  };

  return (
    <Box>
      <Typography variant="h6" sx={{ mb: 2, fontWeight: 600 }}>
        Interaction Details
      </Typography>

      <Grid container spacing={2}>
        <Grid item xs={12}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            HCP Name
          </Typography>
          <Autocomplete
            freeSolo
            options={hcps}
            getOptionLabel={(option) =>
              typeof option === 'string' ? option : option.name
            }
            inputValue={form.hcp_name}
            onInputChange={(_, value) => {
              setSearchInput(value);
              handleFieldChange('hcp_name', value);
            }}
            onChange={(_, value) => {
              if (value && typeof value !== 'string') {
                handleFieldChange('hcp_name', value.name);
                handleFieldChange('hcp_id', value.id);
              }
            }}
            loading={hcpSearchLoading}
            renderInput={(params) => (
              <TextField
                {...params}
                placeholder="Search or select HCP..."
                InputProps={{
                  ...params.InputProps,
                  endAdornment: (
                    <>
                      {hcpSearchLoading ? <CircularProgress size={18} /> : null}
                      {params.InputProps.endAdornment}
                    </>
                  ),
                }}
              />
            )}
            renderOption={(props, option) => (
              <li {...props} key={option.id}>
                <Box>
                  <Typography variant="body2">{option.name}</Typography>
                  <Typography variant="caption" color="text.secondary">
                    {option.specialty} · {option.institution}
                  </Typography>
                </Box>
              </li>
            )}
          />
        </Grid>

        <Grid item xs={12} sm={6}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            Interaction Type
          </Typography>
          <TextField
            select
            value={form.interaction_type}
            onChange={(e) => handleFieldChange('interaction_type', e.target.value)}
          >
            {INTERACTION_TYPES.map((type) => (
              <MenuItem key={type} value={type}>
                {type}
              </MenuItem>
            ))}
          </TextField>
        </Grid>

        <Grid item xs={12} sm={3}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            Date
          </Typography>
          <DatePicker
            value={dayjs(form.interaction_date)}
            onChange={(val) =>
              handleFieldChange('interaction_date', val ? val.format('YYYY-MM-DD') : '')
            }
            slotProps={{ textField: { size: 'small', fullWidth: true } }}
          />
        </Grid>

        <Grid item xs={12} sm={3}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            Time
          </Typography>
          <TimePicker
            value={dayjs(`2000-01-01T${form.interaction_time}`)}
            onChange={(val) =>
              handleFieldChange('interaction_time', val ? val.format('HH:mm') : '')
            }
            slotProps={{ textField: { size: 'small', fullWidth: true } }}
          />
        </Grid>

        <Grid item xs={12}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            Attendees
          </Typography>
          <TextField
            placeholder="Enter names or search..."
            value={form.attendees}
            onChange={(e) => handleFieldChange('attendees', e.target.value)}
          />
        </Grid>

        <Grid item xs={12}>
          <Typography variant="body2" sx={{ mb: 0.5, fontWeight: 500 }}>
            Topics Discussed
          </Typography>
          <TextField
            multiline
            rows={3}
            placeholder="Enter key discussion points..."
            value={form.topics_discussed}
            onChange={(e) => handleFieldChange('topics_discussed', e.target.value)}
          />
        </Grid>
      </Grid>
    </Box>
  );
}
