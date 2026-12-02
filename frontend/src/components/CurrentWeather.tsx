import { formatNumber, formatTemperature } from '../lib/format';
import { describeWeatherCode } from '../lib/weatherCodes';
import type { WeatherResponse } from '../types/weather';

interface CurrentWeatherProps {
  weather: WeatherResponse;
  locationName: string;
}

export function CurrentWeather({ weather, locationName }: CurrentWeatherProps) {
  const { current, current_units: units } = weather;
  const info = describeWeatherCode(current.weather_code);
  const temperatureUnit = units.temperature_2m ?? '°C';

  return (
    <section className="card current">
      <div className="current__main">
        <div>
          <p className="current__location">{locationName}</p>
          <p className="current__desc">{info.description}</p>
          <p className="current__temp">
            {formatTemperature(current.temperature_2m, temperatureUnit)}
          </p>
          <p className="current__feels">
            Ощущается как{' '}
            {formatTemperature(current.apparent_temperature, temperatureUnit)}
          </p>
        </div>
        <div className="current__icon" aria-hidden="true">
          {info.icon}
        </div>
      </div>

      <dl className="current__stats">
        <div>
          <dt>Влажность</dt>
          <dd>
            {formatNumber(current.relative_humidity_2m)}
            {current.relative_humidity_2m !== null ? '%' : ''}
          </dd>
        </div>
        <div>
          <dt>Ветер</dt>
          <dd>
            {formatNumber(current.wind_speed_10m, 1)} {units.wind_speed_10m ?? ''}
          </dd>
        </div>
        <div>
          <dt>Осадки</dt>
          <dd>
            {formatNumber(current.precipitation, 1)} {units.precipitation ?? ''}
          </dd>
        </div>
      </dl>
    </section>
  );
}
