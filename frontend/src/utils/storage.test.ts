import {
  getToken,
  setToken,
  removeToken,
  getRefreshToken,
  setRefreshToken,
  removeRefreshToken,
} from '@/utils/storage';

describe('storage', () => {
  beforeEach(() => {
    localStorage.clear();
  });

  describe('getToken', () => {
    it('returns null when no token is stored', () => {
      expect(getToken()).toBeNull();
    });

    it('returns the stored token', () => {
      localStorage.setItem('ai_clone_token', 'my-token');
      expect(getToken()).toBe('my-token');
    });
  });

  describe('setToken', () => {
    it('stores the token in localStorage', () => {
      setToken('abc123');
      expect(localStorage.getItem('ai_clone_token')).toBe('abc123');
    });
  });

  describe('removeToken', () => {
    it('removes the token from localStorage', () => {
      localStorage.setItem('ai_clone_token', 'to-remove');
      removeToken();
      expect(localStorage.getItem('ai_clone_token')).toBeNull();
    });
  });

  describe('getRefreshToken', () => {
    it('returns null when no refresh token is stored', () => {
      expect(getRefreshToken()).toBeNull();
    });

    it('returns the stored refresh token', () => {
      localStorage.setItem('ai_clone_refresh_token', 'refresh-abc');
      expect(getRefreshToken()).toBe('refresh-abc');
    });
  });

  describe('setRefreshToken', () => {
    it('stores the refresh token in localStorage', () => {
      setRefreshToken('ref-xyz');
      expect(localStorage.getItem('ai_clone_refresh_token')).toBe('ref-xyz');
    });
  });

  describe('removeRefreshToken', () => {
    it('removes the refresh token from localStorage', () => {
      localStorage.setItem('ai_clone_refresh_token', 'to-remove');
      removeRefreshToken();
      expect(localStorage.getItem('ai_clone_refresh_token')).toBeNull();
    });
  });
});
