import axios from 'axios';
import * as storage from '@/utils/storage';

vi.mock('@/utils/storage', () => ({
  getToken: vi.fn(() => null),
  setToken: vi.fn(),
  removeToken: vi.fn(),
  getRefreshToken: vi.fn(() => null),
  setRefreshToken: vi.fn(),
  removeRefreshToken: vi.fn(),
}));

// Must import client AFTER mocking storage so interceptors use mocked functions
import client from '@/api/client';

const reqFulfilled = (client.interceptors.request as any).handlers[0].fulfilled;
const resFulfilled = (client.interceptors.response as any).handlers[0].fulfilled;
const resRejected = (client.interceptors.response as any).handlers[0].rejected;

describe('client', () => {
  const originalLocation = window.location;

  beforeEach(() => {
    vi.clearAllMocks();
    Object.defineProperty(window, 'location', {
      writable: true,
      value: { href: '' },
    });
  });

  afterAll(() => {
    Object.defineProperty(window, 'location', {
      writable: true,
      value: originalLocation,
    });
  });

  it('has correct defaults', () => {
    expect(client.defaults.baseURL).toBe('/api/v1');
    expect(client.defaults.timeout).toBe(30000);
  });

  describe('request interceptor', () => {
    it('adds Authorization header when token exists', () => {
      vi.mocked(storage.getToken).mockReturnValue('my-token');
      const config = { headers: {} as any };
      const result = reqFulfilled(config);
      expect(result.headers.Authorization).toBe('Bearer my-token');
    });

    it('does not add Authorization header when no token', () => {
      vi.mocked(storage.getToken).mockReturnValue(null);
      const config = { headers: {} as any };
      const result = reqFulfilled(config);
      expect(result.headers.Authorization).toBeUndefined();
    });
  });

  describe('response success interceptor', () => {
    it('unwraps ApiResponse data', () => {
      const response = {
        data: { code: 200, data: { id: 1, name: 'test' }, message: 'ok', timestamp: '2026-01-01' },
      };
      const result = resFulfilled(response);
      expect(result).toEqual({ id: 1, name: 'test' });
    });
  });

  describe('response error interceptor', () => {
    it('extracts API error message for non-401 errors', async () => {
      const error = {
        config: {},
        response: { status: 400, data: { code: 40001, message: 'Username already registered' } },
      };
      await expect(resRejected(error)).rejects.toThrow('Username already registered');
    });

    it('rejects non-401 errors directly when no API message', async () => {
      const error = { config: {}, response: { status: 500 } };
      await expect(resRejected(error)).rejects.toBe(error);
    });

    it('rejects 401 with _retry already set', async () => {
      const error = { config: { _retry: true }, response: { status: 401 } };
      await expect(resRejected(error)).rejects.toBe(error);
    });

    it('clears tokens and redirects on 401 when no refresh token', async () => {
      vi.mocked(storage.getRefreshToken).mockReturnValue(null);
      const error = { config: { _retry: false, headers: {} }, response: { status: 401 } };

      await expect(resRejected(error)).rejects.toBe(error);
      expect(storage.removeToken).toHaveBeenCalled();
      expect(storage.removeRefreshToken).toHaveBeenCalled();
      expect(window.location.href).toBe('/app/login');
    });

    it('refreshes token on 401 and retries request', async () => {
      vi.mocked(storage.getRefreshToken).mockReturnValue('valid-refresh');

      vi.spyOn(axios, 'post').mockResolvedValue({
        data: {
          data: { access_token: 'new-access', refresh_token: 'new-refresh', token_type: 'bearer' },
        },
      });

      client.defaults.adapter = vi.fn().mockResolvedValue({
        status: 200,
        statusText: 'OK',
        data: { code: 200, data: { ok: true }, message: '', timestamp: '' },
        headers: {},
        config: {},
      });

      const error = {
        config: { _retry: false, headers: {} as any },
        response: { status: 401 },
      };

      await resRejected(error);

      expect(axios.post).toHaveBeenCalledWith('/api/v1/auth/refresh', { token: 'valid-refresh' });
      expect(storage.setToken).toHaveBeenCalledWith('new-access');
      expect(storage.setRefreshToken).toHaveBeenCalledWith('new-refresh');
      expect(error.config.headers.Authorization).toBe('Bearer new-access');
    });

    it('clears tokens and redirects when refresh fails', async () => {
      vi.mocked(storage.getRefreshToken).mockReturnValue('bad-refresh');
      vi.spyOn(axios, 'post').mockRejectedValue(new Error('refresh failed'));

      const error = {
        config: { _retry: false, headers: {} as any },
        response: { status: 401 },
      };

      await expect(resRejected(error)).rejects.toBe(error);
      expect(storage.removeToken).toHaveBeenCalled();
      expect(storage.removeRefreshToken).toHaveBeenCalled();
      expect(window.location.href).toBe('/app/login');
    });

    it('queues requests while refresh is in progress', async () => {
      vi.mocked(storage.getRefreshToken).mockReturnValue('refresh-token');

      let resolveRefresh!: (value: any) => void;
      vi.spyOn(axios, 'post').mockReturnValue(
        new Promise((resolve) => {
          resolveRefresh = resolve;
        }) as any,
      );

      client.defaults.adapter = vi.fn().mockResolvedValue({
        status: 200,
        statusText: 'OK',
        data: { code: 200, data: 'retried', message: '', timestamp: '' },
        headers: {},
        config: {},
      });

      const error1 = { config: { _retry: false, headers: {} as any }, response: { status: 401 } };
      const error2 = { config: { _retry: false, headers: {} as any }, response: { status: 401 } };

      const p1 = resRejected(error1);
      const p2 = resRejected(error2);

      resolveRefresh({
        data: {
          data: { access_token: 'new-at', refresh_token: 'new-rt', token_type: 'bearer' },
        },
      });

      await p1;
      await p2;

      expect(error2.config.headers.Authorization).toBe('Bearer new-at');
    });

    it('skips token refresh for auth requests (login 401)', async () => {
      const error = {
        config: { url: '/auth/login', headers: {} },
        response: { status: 401, data: { code: 40002, message: 'Invalid username or password' } },
      };
      await expect(resRejected(error)).rejects.toThrow('Invalid username or password');
      expect(storage.removeToken).not.toHaveBeenCalled();
      expect(window.location.href).not.toBe('/app/login');
    });

    it('skips token refresh for auth register 401', async () => {
      const error = {
        config: { url: '/auth/register', headers: {} },
        response: { status: 401, data: { code: 40099, message: 'Auth error' } },
      };
      await expect(resRejected(error)).rejects.toThrow('Auth error');
      expect(storage.removeToken).not.toHaveBeenCalled();
    });

    it('rejects errors without response property', async () => {
      const error = { config: {} };
      await expect(resRejected(error)).rejects.toBe(error);
    });

    it('extracts API message for 403 errors', async () => {
      const error = {
        config: {},
        response: { status: 403, data: { code: 40003, message: 'Account is not active' } },
      };
      await expect(resRejected(error)).rejects.toThrow('Account is not active');
    });
  });
});
