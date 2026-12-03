import { formatHour, formatTemperature } from '../lib/format';
import { describeWeatherCode } from '../lib/weatherCodes';
import type { WeatherResponse } from '../types/weather';

interface CurrentWeatherProps {
  weather: WeatherResponse;
  locationName: string;
  className?: string;
}

export function CurrentWeather({
  weather,
  locationName,
  className = '',
}: CurrentWeatherProps) {
  const { current, current_units: units } = weather;
  const info = describeWeatherCode(current.weather_code);
  const temperatureUnit = units.temperature_2m ?? '°C';

  return (
    <section className={`tile current ${className}`.trim()}>
      <div className="current__head">
        <span className="tile__label">Сейчас</span>
        <span className="current__location">{locationName}</span>
      </div>

      <div className="current__body">
        <div className="current__main">
          <p className="current__temp">
            {formatTemperature(current.temperature_2m, temperatureUnit)}
          </p>
          <p className="current__desc">{info.description}</p>
          <p className="current__feels">
            Ощущается как{' '}
            {formatTemperature(current.apparent_temperature, temperatureUnit)}
          </p>
        </div>
        <div className="current__icon" aria-hidden="true">
          {info.icon}
        </div>
      </div>

      <div className="current__foot">
        <span>{weather.timezone}</span>
        <span>{formatHour(current.time)}</span>
      </div>
    </section>
  );
}
