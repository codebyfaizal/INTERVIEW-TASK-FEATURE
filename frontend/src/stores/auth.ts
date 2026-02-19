/**
 * Simple auth store using Vue 3 reactivity.
 */
import { ref, computed } from 'vue';
import type { User } from '@/types';
import { loginApi } from '@/api';

const user = ref<User | null>(null);
const accessToken = ref<string | null>(localStorage.getItem('access_token'));

export function useAuthStore() {
  const isAuthenticated = computed(() => !!accessToken.value);

  const login = async (username: string, password: string) => {
    const response = await loginApi(username, password);
    user.value = response.user;
    accessToken.value = response.access;
    localStorage.setItem('access_token', response.access);
    localStorage.setItem('refresh_token', response.refresh);
  };

  const logout = () => {
    user.value = null;
    accessToken.value = null;
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  };

  return {
    user,
    accessToken,
    isAuthenticated,
    login,
    logout,
  };
}
