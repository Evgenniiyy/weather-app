import { useCallback, useEffect, useState } from 'react';

export type GeolocationStatus = 'locating' | 'ready' | 'denied' | 'unsupported';

export interface GeoCoordinates {
  latitude: number;
  longitude: number;
}

interface GeolocationState {
  status: GeolocationStatus;
  coordinates: GeoCoordinates | null;
  detect: () => void;
}

const POSITION_OPTIONS: PositionOptions = {
  enableHighAccuracy: false,
  timeout: 10000,
  maximumAge: 600000,
};

function isSupported(): boolean {
  return typeof navigator !== 'undefined' && 'geolocation' in navigator;
}

export function useGeolocation(): GeolocationState {
  const supported = isSupported();
  const [status, setStatus] = useState<GeolocationStatus>(
    supported ? 'locating' : 'unsupported',
  );
  const [coordinates, setCoordinates] = useState<GeoCoordinates | null>(null);

  const detect = useCallback(() => {
    if (!supported) {
      setStatus('unsupported');
      return;
    }

    setStatus('locating');
    navigator.geolocation.getCurrentPosition(
      (position) => {
        setCoordinates({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
        });
        setStatus('ready');
      },
      () => setStatus('denied'),
      POSITION_OPTIONS,
    );
  }, [supported]);

  useEffect(() => {
    if (!supported) {
      return;
    }

    let cancelled = false;

    navigator.geolocation.getCurrentPosition(
      (position) => {
        if (cancelled) return;
        setCoordinates({
          latitude: position.coords.latitude,
          longitude: position.coords.longitude,
        });
        setStatus('ready');
      },
      () => {
        if (!cancelled) setStatus('denied');
      },
      POSITION_OPTIONS,
    );

    return () => {
      cancelled = true;
    };
  }, [supported]);

  return { status, coordinates, detect };
}
