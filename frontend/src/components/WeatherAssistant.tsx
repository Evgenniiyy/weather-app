import { useEffect, useRef, useState } from 'react';

import { getAssistantAdvice } from '../api/assistant';
import { ApiError } from '../api/client';
import { assistantCacheKey, buildAssistantRequest } from '../lib/assistant';
import type { AssistantAdvice } from '../types/assistant';
import type { UnitSystem, WeatherResponse } from '../types/weather';

type Status = 'idle' | 'loading' | 'ready' | 'error';

interface WeatherAssistantProps {
  weather: WeatherResponse;
  locationName: string;
  units: UnitSystem;
}

interface CacheEntry {
  key: string;
  advice: AssistantAdvice;
}

const NOT_CONFIGURED_MESSAGE =
  'Помощник не настроен. Добавьте LLM_BASE_URL, LLM_API_KEY и LLM_MODEL в .env и перезапустите backend.';

export function WeatherAssistant({
  weather,
  locationName,
  units,
}: WeatherAssistantProps) {
  const [open, setOpen] = useState(false);
  const [status, setStatus] = useState<Status>('idle');
  const [advice, setAdvice] = useState<AssistantAdvice | null>(null);
  const [adviceKey, setAdviceKey] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const cacheRef = useRef<CacheEntry | null>(null);
  const controllerRef = useRef<AbortController | null>(null);
  const requestIdRef = useRef(0);

  const cacheKey = assistantCacheKey(weather, locationName, units);
  const isStale = advice !== null && adviceKey !== cacheKey;

  useEffect(() => () => controllerRef.current?.abort(), []);

  async function loadAdvice(key: string) {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    const requestId = ++requestIdRef.current;

    setAdvice(null);
    setAdviceKey(null);
    setError(null);
    setStatus('loading');

    try {
      const result = await getAssistantAdvice(
        buildAssistantRequest(weather, locationName, units),
        controller.signal,
      );
      if (requestId !== requestIdRef.current) return;

      cacheRef.current = { key, advice: result };
      setAdvice(result);
      setAdviceKey(key);
      setStatus('ready');
    } catch (cause) {
      if (controller.signal.aborted || requestId !== requestIdRef.current) return;

      const message =
        cause instanceof ApiError && cause.status === 503
          ? NOT_CONFIGURED_MESSAGE
          : cause instanceof Error
            ? cause.message
            : 'Не удалось получить совет.';
      setError(message);
      setStatus('error');
    }
  }

  function handleOpen() {
    setOpen(true);
    const cached = cacheRef.current;
    if (cached?.key === cacheKey) {
      setAdvice(cached.advice);
      setAdviceKey(cacheKey);
      setError(null);
      setStatus('ready');
      return;
    }
    void loadAdvice(cacheKey);
  }

  function handleClose() {
    setOpen(false);
  }

  return (
    <div className="assistant">
      {open ? (
        <section className="assistant__panel" aria-label="ИИ-помощник по одежде">
          <header className="assistant__head">
            <div>
              <span className="assistant__eyebrow">ИИ-помощник</span>
              <h2 className="assistant__title">Как одеться</h2>
            </div>
            <button
              type="button"
              className="assistant__close"
              onClick={handleClose}
              aria-label="Свернуть помощника"
            >
              ×
            </button>
          </header>

          <div className="assistant__body" aria-live="polite">
            {status === 'loading' && (
              <div className="assistant__loading">
                <span className="assistant__spinner" aria-hidden="true" />
                Подбираю совет…
              </div>
            )}

            {status === 'error' && error && (
              <p className="assistant__error">{error}</p>
            )}

            {advice && status !== 'loading' && (
              <>
                <p className="assistant__summary">{advice.summary}</p>

                <div className="assistant__group">
                  <h3 className="assistant__section">Как одеться</h3>
                  <ul className="assistant__list">
                    {advice.clothing.map((item, index) => (
                      <li key={`${item}-${index}`} className="assistant__item">
                        {item}
                      </li>
                    ))}
                  </ul>
                </div>

                {advice.tips.length > 0 && (
                  <div className="assistant__group">
                    <h3 className="assistant__section">Советы</h3>
                    <ul className="assistant__tips">
                      {advice.tips.map((tip, index) => (
                        <li key={`${tip}-${index}`} className="assistant__tip">
                          {tip}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </>
            )}
          </div>

          <footer className="assistant__foot">
            <span className="assistant__meta">
              {isStale ? 'Погода изменилась — обновите совет' : 'По текущей погоде'}
            </span>
            <button
              type="button"
              className="assistant__refresh"
              onClick={() => void loadAdvice(cacheKey)}
              disabled={status === 'loading'}
            >
              Обновить
            </button>
          </footer>
        </section>
      ) : (
        <button
          type="button"
          className="assistant__launcher"
          onClick={handleOpen}
          aria-label="Открыть ИИ-помощника"
        >
          <span className="assistant__launcher-icon" aria-hidden="true">
            ✨
          </span>
          <span className="assistant__launcher-text">ИИ-помощник</span>
        </button>
      )}
    </div>
  );
}
