// Pure helpers used by the irrigation form. Kept free of React, network and
// database code so they can be unit tested.

export const CROP_TYPES = [
  'Coffee', 'Garden Flowers', 'Groundnuts', 'Maize',
  'Paddy', 'Potato', 'Pulse', 'Sugarcane', 'Wheat', 'Cotton',
] as const;

export type CropType = (typeof CROP_TYPES)[number];

export interface PredictPayload {
  SoilMoisture: number;
  temperature: number;
  Humidity: number;
  [crop: string]: number;
}

/** One-hot encode the selected crop: { Coffee: 0, Maize: 1, ... }. */
export function buildCropValues(selected: string): Record<string, number> {
  return CROP_TYPES.reduce((acc, crop) => {
    acc[crop] = crop === selected ? 1 : 0;
    return acc;
  }, {} as Record<string, number>);
}

/** Body sent to the Flask /predict endpoint. */
export function buildPredictPayload(
  soilMoisture: number,
  temperature: number,
  humidity: number,
  cropType: string,
): PredictPayload {
  return {
    SoilMoisture: soilMoisture,
    temperature,
    Humidity: humidity,
    ...buildCropValues(cropType),
  };
}

/** Message and colour of the alert shown after a prediction. */
export function alertForPrediction(prediction: number): {
  message: string;
  type: 'success' | 'warning';
} {
  return prediction === 0
    ? { message: 'No need to irrigate right now.', type: 'success' }
    : { message: 'Need to irrigate.', type: 'warning' };
}

/** Format an OpenWeather reading, or null if the response has no data. */
export function parseWeather(
  data: unknown,
): { temperature: string; humidity: string } | null {
  const main = (data as { main?: { temp?: unknown; humidity?: unknown } } | null)?.main;
  if (!main || typeof main.temp !== 'number' || typeof main.humidity !== 'number') {
    return null;
  }
  return {
    temperature: main.temp.toFixed(2),
    humidity: main.humidity.toFixed(2),
  };
}

/** True when the value is a finite number the model can use. */
export function isValidReading(value: string | number): boolean {
  if (typeof value === 'string' && value.trim() === '') return false;
  return Number.isFinite(Number(value));
}
