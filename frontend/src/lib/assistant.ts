import type { AssistantRequest } from '../types/assistant';
import type { UnitSystem, WeatherResponse } from '../types/weather';
import { describeWeatherCode } from './weatherCodes';

const DEFAULT_UNITS: Record<UnitSystem, { temperature: string; wind: string; precipitation: string }> = {
  metric: { temperature: '°C', wind: 'км/ч', precipitation: 'мм' },
  imperial: { temperature: '°F', wind: 'миль/ч', precipitation: 'дюйм' },
};

export function buildAssistantRequest(
  weather: WeatherResponse,
  locationName: string,
  units: UnitSystem,
): AssistantRequest {
  const current = weather.current;
  const currentInfo = describeWeatherCode(current.weather_code);
  const todayCode = weather.daily.weather_code[0] ?? null;
  const todayInfo = describeWeatherCode(todayCode);
  const defaults = DEFAULT_UNITS[units];

  return {
    location_name: locationName,
    units,
    temperature_unit: weather.current_units.temperature_2m ?? defaults.temperature,
    wind_speed_unit: weather.current_units.wind_speed_10m ?? defaults.wind,
    precipitation_unit: weather.current_units.precipitation ?? defaults.precipitation,
    current: {
      temperature: current.temperature_2m,
      apparent_temperature: current.apparent_temperature,
      relative_humidity: current.relative_humidity_2m,
      precipitation: current.precipitation,
      weather_code: current.weather_code,
      weather_description: currentInfo.description,
      wind_speed: current.wind_speed_10m,
      is_day: current.is_day,
    },
    today: {
      temperature_max: weather.daily.temperature_2m_max[0] ?? null,
      temperature_min: weather.daily.temperature_2m_min[0] ?? null,
      precipitation_probability_max:
        weather.daily.precipitation_probability_max[0] ?? null,
      weather_code: todayCode,
      weather_description: todayInfo.description,
    },
  };
}

export function assistantCacheKey(
  weather: WeatherResponse,
  locationName: string,
  units: UnitSystem,
): string {
  return [
    locationName,
    units,
    weather.current.time,
    weather.daily.time[0] ?? '',
  ].join('|');
}
