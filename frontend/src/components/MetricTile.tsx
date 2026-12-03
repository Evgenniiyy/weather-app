interface MetricTileProps {
  label: string;
  value: string;
  unit?: string;
  hint?: string;
  icon?: string;
  className?: string;
}

export function MetricTile({
  label,
  value,
  unit,
  hint,
  icon,
  className = '',
}: MetricTileProps) {
  return (
    <section className={`tile metric ${className}`.trim()}>
      <div className="metric__top">
        <span className="tile__label">{label}</span>
        {icon && (
          <span className="metric__icon" aria-hidden="true">
            {icon}
          </span>
        )}
      </div>
      <p className="metric__value">
        {value}
        {unit && value !== '—' && <span className="metric__unit">{unit}</span>}
      </p>
      {hint && <p className="metric__hint">{hint}</p>}
    </section>
  );
}
