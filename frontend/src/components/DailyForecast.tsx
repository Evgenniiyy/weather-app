import { formatDay, formatTemperature } from '../lib/format';
import { describeWeatherCode } from '../lib/weatherCodes';
import type { DailyWeather } from '../types/weather';

interface DailyForecastProps {
  daily: DailyWeather;
  units: Record<string, string>;
}

export function DailyForecast({ daily, units }: DailyForecastProps) {
  const temperatureUnit = units.temperature_2m_max ?? '°C';

  return (
    <section className="card daily">
      <header className="card__header">
        <h2>Прогноз на неделю</h2>
      </header>

      <ul className="daily__list">
        {daily.time.map((day, index) => {
          const info = describeWeatherCode(daily.weather_code[index] ?? null);
          const precipitation = daily.precipitation_probability_max[index];

          return (
            <li key={day} className="daily__item">
              <span className="daily__day">{formatDay(day)}</span>
              <span className="daily__icon" title={info.description}>
                {info.icon}
              </span>
              <span className="daily__precip">
                {precipitation !== null && precipitation !== undefined
                  ? `💧 ${precipitation}%`
                  : ''}
              </span>
              <span className="daily__temps">
                <span className="daily__max">
                  {formatTemperature(daily.temperature_2m_max[index], temperatureUnit)}
                </span>
                <span className="daily__min">
                  {formatTemperature(daily.temperature_2m_min[index], temperatureUnit)}
                </span>
              </span>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
