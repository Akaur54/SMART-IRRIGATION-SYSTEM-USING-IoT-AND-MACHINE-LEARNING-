// TC-40 to TC-55: frontend helpers in lib/irrigation.ts and lib/utils.ts
import { describe, expect, it } from 'vitest';
import {
  CROP_TYPES,
  alertForPrediction,
  buildCropValues,
  buildPredictPayload,
  isValidReading,
  parseWeather,
} from '@/lib/irrigation';
import { cn } from '@/lib/utils';

describe('buildCropValues', () => {
  it('TC-40 has one key per crop (10 crops)', () => {
    expect(Object.keys(buildCropValues('Maize'))).toHaveLength(10);
  });

  it.each(CROP_TYPES)('TC-41 one-hot encodes %s', (crop) => {
    const values = buildCropValues(crop);
    expect(values[crop]).toBe(1);
    expect(Object.values(values).reduce((a, b) => a + b, 0)).toBe(1);
  });

  it('TC-42 no crop selected gives all zeros', () => {
    expect(Object.values(buildCropValues('')).every((v) => v === 0)).toBe(true);
  });

  it('TC-43 unknown crop gives all zeros', () => {
    expect(Object.values(buildCropValues('Banana')).every((v) => v === 0)).toBe(true);
  });

  it('TC-44 crop names are case-sensitive', () => {
    expect(buildCropValues('maize').Maize).toBe(0);
  });
});

describe('buildPredictPayload', () => {
  it('TC-45 uses the key names the Flask server reads', () => {
    const body = buildPredictPayload(187, 31.5, 44, 'Wheat');
    expect(body).toMatchObject({ SoilMoisture: 187, temperature: 31.5, Humidity: 44, Wheat: 1, Maize: 0 });
  });

  it('TC-46 has 13 fields, matching the 13 model features', () => {
    expect(Object.keys(buildPredictPayload(1, 2, 3, 'Paddy'))).toHaveLength(13);
  });

  it('TC-47 keeps numeric edge values unchanged', () => {
    const body = buildPredictPayload(0, -5, 100, 'Cotton');
    expect([body.SoilMoisture, body.temperature, body.Humidity]).toEqual([0, -5, 100]);
  });
});

describe('alertForPrediction', () => {
  it('TC-48 prediction 0 means no irrigation (green)', () => {
    expect(alertForPrediction(0)).toEqual({ message: 'No need to irrigate right now.', type: 'success' });
  });

  it('TC-49 prediction 1 means irrigate (yellow)', () => {
    expect(alertForPrediction(1)).toEqual({ message: 'Need to irrigate.', type: 'warning' });
  });
});

describe('parseWeather', () => {
  it('TC-50 formats temperature and humidity to 2 decimals', () => {
    expect(parseWeather({ main: { temp: 28.456, humidity: 61 } })).toEqual({ temperature: '28.46', humidity: '61.00' });
  });

  it('TC-51 returns null for "city not found" response', () => {
    expect(parseWeather({ cod: '404', message: 'city not found' })).toBeNull();
  });

  it('TC-52 returns null for null / malformed data', () => {
    expect(parseWeather(null)).toBeNull();
    expect(parseWeather({ main: { temp: '28' } })).toBeNull();
  });

  it('TC-53 handles negative and zero temperatures', () => {
    expect(parseWeather({ main: { temp: -3.2, humidity: 0 } })).toEqual({ temperature: '-3.20', humidity: '0.00' });
  });
});

describe('isValidReading', () => {
  it.each([['0', true], ['187', true], ['12.5', true], [42, true], ['', false], ['  ', false], ['abc', false], [NaN, false], [Infinity, false]])(
    'TC-54 isValidReading(%j) is %s',
    (value, expected) => {
      expect(isValidReading(value as string | number)).toBe(expected);
    },
  );
});

describe('cn', () => {
  it('TC-55 merges Tailwind classes, last one wins', () => {
    expect(cn('p-2', 'p-4', false && 'hidden', 'text-sm')).toBe('p-4 text-sm');
  });
});
