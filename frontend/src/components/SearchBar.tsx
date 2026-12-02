import { useEffect, useRef, useState } from 'react';
import type { FocusEvent } from 'react';

import { searchLocations } from '../api/weather';
import { useDebounce } from '../hooks/useDebounce';
import type { GeoLocation } from '../types/weather';

interface SearchBarProps {
  onSelect: (location: GeoLocation) => void;
}

export function SearchBar({ onSelect }: SearchBarProps) {
  const [query, setQuery] = useState('');
  const [results, setResults] = useState<GeoLocation[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [open, setOpen] = useState(false);
  const debouncedQuery = useDebounce(query.trim(), 300);
  const skipSearchRef = useRef<string | null>(null);

  useEffect(() => {
    if (skipSearchRef.current === debouncedQuery) {
      skipSearchRef.current = null;
      return;
    }

    if (debouncedQuery.length < 2) {
      return;
    }

    let cancelled = false;

    searchLocations(debouncedQuery)
      .then((items) => {
        if (cancelled) return;
        setResults(items);
        setOpen(true);
      })
      .catch((cause: unknown) => {
        if (cancelled) return;
        setResults([]);
        setError(cause instanceof Error ? cause.message : 'Не удалось выполнить поиск');
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });

    return () => {
      cancelled = true;
    };
  }, [debouncedQuery]);

  function handleSelect(location: GeoLocation) {
    const label = location.country ? `${location.name}, ${location.country}` : location.name;
    skipSearchRef.current = label;
    onSelect(location);
    setQuery(label);
    setOpen(false);
    setResults([]);
    setLoading(false);
    setError(null);
  }

  function handleQueryChange(value: string) {
    setQuery(value);
    setOpen(true);

    if (value.trim().length >= 2) {
      setLoading(true);
      setError(null);
    } else {
      setResults([]);
      setLoading(false);
      setError(null);
    }
  }

  function handleBlur(event: FocusEvent<HTMLDivElement>) {
    if (!event.currentTarget.contains(event.relatedTarget as Node | null)) {
      setOpen(false);
    }
  }

  const showEmpty =
    open && !loading && !error && debouncedQuery.length >= 2 && results.length === 0;

  return (
    <div className="search" onBlur={handleBlur}>
      <div className="search__field">
        <span className="search__icon" aria-hidden="true">
          🔍
        </span>
        <input
          type="search"
          value={query}
          onChange={(event) => handleQueryChange(event.target.value)}
          onFocus={() => setOpen(true)}
          placeholder="Найти город…"
          aria-label="Поиск города"
          autoComplete="off"
        />
        {loading && <span className="search__spinner" aria-label="Загрузка" />}
      </div>

      {error && <p className="search__error">{error}</p>}

      {open && results.length > 0 && (
        <ul className="search__results">
          {results.map((location) => (
            <li key={location.id}>
              <button type="button" onClick={() => handleSelect(location)}>
                <span>{location.name}</span>
                <span className="muted">
                  {[location.admin1, location.country].filter(Boolean).join(', ')}
                </span>
              </button>
            </li>
          ))}
        </ul>
      )}

      {showEmpty && <p className="search__empty">Ничего не найдено</p>}
    </div>
  );
}
