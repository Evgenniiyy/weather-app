import { describe, expect, it } from 'vitest';

import type { WeatherResponse } from '../types/weather';
import { assistantCacheKey, buildAssistantRequest } from './assistant';

function makeWeather(overrides: Partial<WeatherResponse> = {}): WeatherResponse {
  return {
    latitude: 55.75,
    longitude: 37.61,
    timezone: 'Europe/Moscow',
    timezone_abbreviation: 'MSK',
    elevation: 150,
    current: {
      time: '2026-12-02T12:00',
      temperature_2m: -3,
      apparent_temperature: -7,
      relative_humidity_2m: 80,
      precipitation: 0,
      weather_code: 71,
      wind_speed_10m: 12,
      is_day: 1,
    },
    current_units: {
      temperature_2m: '°C',
      wind_speed_10m: 'км/ч',
      precipitation: 'мм',
    },
    hourly: {
      time: [],
      temperature_2m: [],
      precipitation_probability: [],
      weather_code: [],
    },
    hourly_units: {},
    daily: {
      time: ['2026-12-02'],
      weather_code: [71],
      temperature_2m_max: [-1],
      temperature_2m_min: [-5],
      precipitation_probability_max: [20],
      sunrise: ['2026-12-02T08:30'],
      sunset: ['2026-12-02T16:00'],
    },
    daily_units: { temperature_2m_max: '°C' },
    ...overrides,
  };
}

describe('buildAssistantRequest', () => {
  it('maps current and today weather into the assistant payload', () => {
    const payload = buildAssistantRequest(makeWeather(), 'Москва, Россия', 'metric');

    expect(payload.location_name).toBe('Москва, Россия');
    expect(payload.units).toBe('metric');
    expect(payload.temperature_unit).toBe('°C');
    expect(payload.current.temperature).toBe(-3);
    expect(payload.current.weather_description).toBe('Небольшой снег');
    expect(payload.today.temperature_min).toBe(-5);
    expect(payload.today.temperature_max).toBe(-1);
    expect(payload.today.precipitation_probability_max).toBe(20);
  });

  it('falls back to unit labels when the response has no units', () => {
    const payload = buildAssistantRequest(
      makeWeather({ current_units: {}, daily_units: {} }),
      'Москва',
      'imperial',
    );

    expect(payload.temperature_unit).toBe('°F');
    expect(payload.wind_speed_unit).toBe('миль/ч');
    expect(payload.precipitation_unit).toBe('дюйм');
  });
});

describe('assistantCacheKey', () => {
  it('changes when location, units or forecast time changes', () => {
    const weather = makeWeather();
    const base = assistantCacheKey(weather, 'Москва', 'metric');

    expect(assistantCacheKey(weather, 'Сочи', 'metric')).not.toBe(base);
    expect(assistantCacheKey(weather, 'Москва', 'imperial')).not.toBe(base);
    expect(
      assistantCacheKey(
        makeWeather({
          current: { ...weather.current, time: '2026-12-02T13:00' },
        }),
        'Москва',
        'metric',
      ),
    ).not.toBe(base);
  });
});
