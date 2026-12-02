import { describe, expect, it } from 'vitest';

import { formatHour, formatNumber, formatTemperature } from './format';

describe('formatTemperature', () => {
  it('rounds values and appends the unit', () => {
    expect(formatTemperature(-3.4, '°C')).toBe('-3°C');
    expect(formatTemperature(21.6, '°F')).toBe('22°F');
  });

  it('renders a placeholder for missing values', () => {
    expect(formatTemperature(null)).toBe('—');
    expect(formatTemperature(undefined)).toBe('—');
  });
});

describe('formatNumber', () => {
  it('respects fraction digits', () => {
    expect(formatNumber(12.345, 1)).toBe('12.3');
    expect(formatNumber(80)).toBe('80');
  });

  it('renders a placeholder for missing values', () => {
    expect(formatNumber(null)).toBe('—');
  });
});

describe('formatHour', () => {
  it('formats local ISO timestamps without timezone shifting', () => {
    expect(formatHour('2026-12-02T15:00')).toBe('15:00');
    expect(formatHour('2026-12-02T09:30')).toBe('09:30');
  });
});
