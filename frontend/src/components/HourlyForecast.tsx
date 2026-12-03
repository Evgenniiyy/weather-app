import { formatHour } from '../lib/format';
import { describeWeatherCode } from '../lib/weatherCodes';
import type { HourlyWeather } from '../types/weather';

interface HourlyForecastProps {
  hourly: HourlyWeather;
  units: Record<string, string>;
  className?: string;
}

interface HourlyPoint {
  time: string;
  temp: number;
  code: number | null;
}

export function HourlyForecast({
  hourly,
  units,
  className = '',
}: HourlyForecastProps) {
  const points: HourlyPoint[] = hourly.time.slice(0, 24).flatMap((time, index) => {
    const temp = hourly.temperature_2m[index];
    if (temp === null || temp === undefined) {
      return [];
    }
    return [{ time, temp, code: hourly.weather_code[index] ?? null }];
  });

  if (points.length < 2) {
    return null;
  }

  const width = 760;
  const height = 240;
  const padX = 36;
  const padTop = 48;
  const padBottom = 56;
  const temperatures = points.map((point) => point.temp);
  const min = Math.min(...temperatures);
  const max = Math.max(...temperatures);
  const span = max - min || 1;
  const stepX = (width - padX * 2) / (points.length - 1);

  const coords = points.map((point, index) => ({
    ...point,
    x: padX + index * stepX,
    y: padTop + (1 - (point.temp - min) / span) * (height - padTop - padBottom),
  }));

  const line = coords.map((point) => `${point.x.toFixed(1)},${point.y.toFixed(1)}`).join(' ');
  const last = coords[coords.length - 1];
  const area = `${padX},${height - padBottom} ${line} ${last.x.toFixed(1)},${height - padBottom}`;
  const temperatureUnit = units.temperature_2m ?? '°C';

  return (
    <section className={`tile hourly ${className}`.trim()}>
      <header className="tile__head">
        <h2>Почасовой прогноз</h2>
        <span className="muted">24 часа</span>
      </header>

      <div className="hourly__chart">
        <svg
          viewBox={`0 0 ${width} ${height}`}
          role="img"
          aria-label="График температуры по часам"
        >
          <defs>
            <linearGradient id="hourly-area" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="rgba(201, 169, 106, 0.34)" />
              <stop offset="100%" stopColor="rgba(201, 169, 106, 0.02)" />
            </linearGradient>
          </defs>
          <polygon points={area} fill="url(#hourly-area)" />
          <polyline
            points={line}
            fill="none"
            stroke="#c9a96a"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
          />
          {coords.map((point, index) => {
            const showLabel = index % 3 === 0 || index === coords.length - 1;
            return (
              <g key={point.time}>
                <circle cx={point.x} cy={point.y} r="3" fill="#e8cf96" />
                {showLabel && (
                  <>
                    <text x={point.x} y={point.y - 12} textAnchor="middle" className="hourly__temp">
                      {Math.round(point.temp)}
                      {temperatureUnit}
                    </text>
                    <text x={point.x} y={height - 26} textAnchor="middle" className="hourly__label">
                      {formatHour(point.time)}
                    </text>
                    <text x={point.x} y={height - 8} textAnchor="middle" className="hourly__icon">
                      {describeWeatherCode(point.code).icon}
                    </text>
                  </>
                )}
              </g>
            );
          })}
        </svg>
      </div>
    </section>
  );
}
