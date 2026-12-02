import type { UnitSystem } from '../types/weather';

interface UnitToggleProps {
  units: UnitSystem;
  onChange: (units: UnitSystem) => void;
}

export function UnitToggle({ units, onChange }: UnitToggleProps) {
  return (
    <div className="unit-toggle" role="group" aria-label="Единицы измерения">
      <button
        type="button"
        className={units === 'metric' ? 'is-active' : ''}
        aria-pressed={units === 'metric'}
        onClick={() => onChange('metric')}
      >
        °C
      </button>
      <button
        type="button"
        className={units === 'imperial' ? 'is-active' : ''}
        aria-pressed={units === 'imperial'}
        onClick={() => onChange('imperial')}
      >
        °F
      </button>
    </div>
  );
}
