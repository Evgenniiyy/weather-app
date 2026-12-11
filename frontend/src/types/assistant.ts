import type { UnitSystem } from './weather';

export interface AssistantCurrentPayload {
  temperature: number | null;
  apparent_temperature: number | null;
  relative_humidity: number | null;
  precipitation: number | null;
  weather_code: number | null;
  weather_description: string;
  wind_speed: number | null;
  is_day: number | null;
}

export interface AssistantTodayPayload {
  temperature_max: number | null;
  temperature_min: number | null;
  precipitation_probability_max: number | null;
  weather_code: number | null;
  weather_description: string;
}

export interface AssistantRequest {
  location_name: string;
  units: UnitSystem;
  temperature_unit: string;
  wind_speed_unit: string;
  precipitation_unit: string;
  current: AssistantCurrentPayload;
  today: AssistantTodayPayload;
}

export interface AssistantAdvice {
  summary: string;
  clothing: string[];
  tips: string[];
}
