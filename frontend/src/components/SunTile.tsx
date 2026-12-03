import { formatHour } from '../lib/format';
import type { DailyWeather } from '../types/weather';

interface SunTileProps {
  daily: DailyWeather;
  className?: string;
}

export function SunTile({ daily, className = '' }: SunTileProps) {
  const sunrise = daily.sunrise[0];
  const sunset = daily.sunset[0];

  return (
    <section className={`tile sun ${className}`.trim()}>
      <span className="tile__label">Солнце</span>

      <div className="sun__row">
        <span className="sun__icon" aria-hidden="true">
          🌅
        </span>
        <span className="sun__text">
          <span className="sun__caption">Восход</span>
          <span className="sun__value">{sunrise ? formatHour(sunrise) : '—'}</span>
        </span>
      </div>

      <div className="sun__row">
        <span className="sun__icon" aria-hidden="true">
          🌇
        </span>
        <span className="sun__text">
          <span className="sun__caption">Закат</span>
          <span className="sun__value">{sunset ? formatHour(sunset) : '—'}</span>
        </span>
      </div>
    </section>
  );
}
