const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? '/api').replace(/\/$/, '');

export class ApiError extends Error {
  readonly status?: number;

  constructor(message: string, status?: number) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
  }
}

type QueryValue = string | number | undefined;

export async function apiGet<T>(
  path: string,
  params: Record<string, QueryValue> = {},
): Promise<T> {
  const url = new URL(`${API_BASE_URL}${path}`, window.location.origin);

  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== '') {
      url.searchParams.set(key, String(value));
    }
  }

  let response: Response;
  try {
    response = await fetch(url);
  } catch {
    throw new ApiError('Не удалось связаться с сервером');
  }

  if (!response.ok) {
    let message = `Ошибка запроса (${response.status})`;
    try {
      const body: unknown = await response.json();
      if (body && typeof body === 'object') {
        const record = body as Record<string, unknown>;
        if (typeof record.detail === 'string') {
          message = record.detail;
        } else if (typeof record.error === 'string') {
          message = record.error;
        }
      }
    } catch {
      // Response body is not JSON; keep the default message.
    }
    throw new ApiError(message, response.status);
  }

  return (await response.json()) as T;
}
