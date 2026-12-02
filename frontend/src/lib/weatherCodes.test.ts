import { describe, expect, it } from 'vitest';

import { describeWeatherCode } from './weatherCodes';

describe('describeWeatherCode', () => {
  it('maps known codes to Russian descriptions', () => {
    expect(describeWeatherCode(0).description).toBe('Ясно');
    expect(describeWeatherCode(71).description).toBe('Небольшой снег');
    expect(describeWeatherCode(95).description).toBe('Гроза');
  });

  it('handles missing and unknown codes', () => {
    expect(describeWeatherCode(null).description).toBe('Нет данных');
    expect(describeWeatherCode(undefined).description).toBe('Нет данных');
    expect(describeWeatherCode(1234).description).toBe('Неизвестно');
  });
});
