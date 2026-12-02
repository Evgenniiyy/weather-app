import { apiGet } from './client';
import type { GeoLocation, UnitSystem, WeatherResponse } from '../types/weather';

export async function searchLocations(query: string): Promise<GeoLocation[]> {
  const response = await apiGet<{ results: GeoLocation[] }>('/v1/geocode', {
    name: query,
    count: 6,
    language: 'ru',
  });
  return response.results;
}

export function reverseGeocode(latitude: number, longitude: number): Promise<GeoLocation> {
  return apiGet<GeoLocation>('/v1/reverse-geocode', { latitude, longitude });
}

export function getWeather(
  latitude: number,
  longitude: number,
  units: UnitSystem,
): Promise<WeatherResponse> {
  return apiGet<WeatherResponse>('/v1/weather', { latitude, longitude, units });
}
