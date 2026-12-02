import { useEffect, useRef, useState } from 'react';

import { getWeather, reverseGeocode } from './api/weather';
import { CurrentWeather } from './components/CurrentWeather';
import { DailyForecast } from './components/DailyForecast';
import { HourlyForecast } from './components/HourlyForecast';
import { NeuralBackdrop } from './components/NeuralBackdrop';
import { SearchBar } from './components/SearchBar';
import { UnitToggle } from './components/UnitToggle';
import { useGeolocation } from './hooks/useGeolocation';
import type { GeoLocation, UnitSystem, WeatherResponse } from './types/weather';

function readStoredUnits(): UnitSystem {
  try {
    return localStorage.getItem('weather.units') === 'imperial' ? 'imperial' : 'metric';
  } catch {
    return 'metric';
  }
}

export default function App() {
  const [location, setLocation] = useState<GeoLocation | null>(null);
  const [units, setUnits] = useState<UnitSystem>(readStoredUnits);
  const [weather, setWeather] = useState<WeatherResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const manualSelectionRef = useRef(false);

  const { status: geoStatus, coordinates, detect } = useGeolocation();

  useEffect(() => {
    try {
      localStorage.setItem('weather.units', units);
    } catch {
      // Storage may be unavailable; units still work in memory.
    }
  }, [units]);

  useEffect(() => {
    if (!location) return;

    let cancelled = false;

    getWeather(location.latitude, location.longitude, units)
      .then((data) => {
        if (!cancelled) {
          setWeather(data);
          setError(null);
        }
      })
      .catch((cause: unknown) => {
        if (!cancelled) {
          setError(cause instanceof Error ? cause.message : 'Не удалось загрузить погоду');
        }
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [location, units]);

  useEffect(() => {
    if (!coordinates || manualSelectionRef.current) return;

    let cancelled = false;

    reverseGeocode(coordinates.latitude, coordinates.longitude)
      .then((place) => {
        if (cancelled) return;
        setLocation({
          ...place,
          latitude: coordinates.latitude,
          longitude: coordinates.longitude,
        });
        setLoading(true);
        setError(null);
      })
      .catch(() => {
        if (cancelled) return;
        setLocation({
          id: 0,
          name: 'Моё местоположение',
          latitude: coordinates.latitude,
          longitude: coordinates.longitude,
          country: null,
          admin1: null,
          timezone: null,
        });
        setLoading(true);
        setError(null);
      });

    return () => {
      cancelled = true;
    };
  }, [coordinates]);

  function handleSelectLocation(nextLocation: GeoLocation) {
    manualSelectionRef.current = true;
    setLocation(nextLocation);
    setLoading(true);
    setError(null);
  }

  function handleUnitsChange(nextUnits: UnitSystem) {
    setUnits(nextUnits);
    if (location) {
      setLoading(true);
      setError(null);
    }
  }

  function handleDetectLocation() {
    manualSelectionRef.current = false;
    detect();
  }

  const locationName = location
    ? [location.name, location.country].filter(Boolean).join(', ')
    : '';

  const isBootstrapping =
    (geoStatus === 'locating' && !location) ||
    (coordinates !== null && !location && !error);
  const isBusy = loading || isBootstrapping;

  return (
    <div className="app">
      <NeuralBackdrop />

      <header className="app__header">
        <div className="brand">
          <span className="brand__mark" aria-hidden="true">
            ◈
          </span>
          <div>
            <h1>Погода</h1>
            <p className="brand__tagline">Neuro Classic</p>
          </div>
        </div>

        <div className="app__actions">
          <button
            type="button"
            className="ghost-button"
            onClick={handleDetectLocation}
            disabled={geoStatus === 'locating'}
          >
            <span aria-hidden="true">⌖</span>
            {geoStatus === 'locating' ? 'Определяем…' : 'Моё местоположение'}
          </button>
          <UnitToggle units={units} onChange={handleUnitsChange} />
        </div>
      </header>

      <main className="app__main">
        <SearchBar onSelect={handleSelectLocation} />

        {geoStatus === 'denied' && !location && (
          <p className="geo-hint">
            Геолокация недоступна — разрешите доступ в браузере или найдите город вручную.
          </p>
        )}

        {isBusy && (
          <div className="state">
            {isBootstrapping
              ? 'Определяем ваше местоположение…'
              : 'Загружаем прогноз…'}
          </div>
        )}

        {!isBusy && error && <div className="state state--error">{error}</div>}

        {!isBusy && !error && weather && location && (
          <div className="forecast">
            <CurrentWeather weather={weather} locationName={locationName} />
            <HourlyForecast hourly={weather.hourly} units={weather.hourly_units} />
            <DailyForecast daily={weather.daily} units={weather.daily_units} />
          </div>
        )}

        {!isBusy && !error && !weather && (
          <div className="state state--empty">
            <p>Найдите город, чтобы увидеть прогноз погоды.</p>
          </div>
        )}
      </main>

      <footer className="app__footer">
        <span>Данные:</span>
        <a href="https://open-meteo.com/" target="_blank" rel="noreferrer">
          Open-Meteo
        </a>
        <span className="app__footer-sep" aria-hidden="true">
          ·
        </span>
        <a href="https://www.openstreetmap.org/" target="_blank" rel="noreferrer">
          OpenStreetMap
        </a>
      </footer>
    </div>
  );
}
