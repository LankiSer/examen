import { defineStore } from "pinia";
import { ref, computed } from "vue";
import api, { setAuthToken } from "@/api";

const TOKEN_KEY = "access_token";

export const useAuthStore = defineStore("auth", () => {
  const token = ref(localStorage.getItem(TOKEN_KEY) || "");
  const user = ref(null);

  if (token.value) {
    setAuthToken(token.value);
  }

  const isAuthenticated = computed(() => Boolean(token.value));
  const isAdmin = computed(() => user.value?.role === "admin");

  async function fetchMe() {
    if (!token.value) return;
    const { data } = await api.get("/auth/me");
    user.value = data;
  }

  function persistToken(t) {
    token.value = t;
    if (t) {
      localStorage.setItem(TOKEN_KEY, t);
      setAuthToken(t);
    } else {
      localStorage.removeItem(TOKEN_KEY);
      setAuthToken(null);
    }
  }

  async function login(email, password) {
    const { data } = await api.post("/auth/login", { email, password });
    persistToken(data.access_token);
    await fetchMe();
  }

  async function register(email, password) {
    await api.post("/auth/register", { email, password });
    await login(email, password);
  }

  function logout() {
    persistToken("");
    user.value = null;
  }

  return {
    token,
    user,
    isAuthenticated,
    isAdmin,
    fetchMe,
    login,
    register,
    logout,
  };
});
