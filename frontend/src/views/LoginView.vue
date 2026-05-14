<template>
  <div class="flex min-h-screen items-center justify-center px-4 py-12">
  <div class="mx-auto w-full max-w-md rounded-xl border border-slate-200 bg-white p-8 shadow-sm">
    <h1 class="text-xl font-semibold text-slate-900">Вход</h1>
    <p class="mt-1 text-sm text-slate-500">API: FastAPI + SQLite</p>
    <form class="mt-6 space-y-4" @submit.prevent="submit">
      <div>
        <label class="block text-sm font-medium text-slate-700">Email</label>
        <input
          v-model="email"
          type="email"
          required
          class="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-slate-500 focus:outline-none focus:ring-1 focus:ring-slate-500"
        />
      </div>
      <div>
        <label class="block text-sm font-medium text-slate-700">Пароль</label>
        <input
          v-model="password"
          type="password"
          required
          minlength="4"
          class="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm shadow-sm focus:border-slate-500 focus:outline-none focus:ring-1 focus:ring-slate-500"
        />
      </div>
      <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
      <button
        type="submit"
        class="w-full rounded-md bg-slate-900 px-3 py-2 text-sm font-medium text-white hover:bg-slate-800 disabled:opacity-50"
        :disabled="loading"
      >
        {{ loading ? "Вход…" : "Войти" }}
      </button>
    </form>
    <p class="mt-4 text-center text-sm text-slate-600">
      Нет аккаунта?
      <router-link class="font-medium text-slate-900 underline" to="/register">
        Регистрация
      </router-link>
    </p>
  </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const email = ref("");
const password = ref("");
const error = ref("");
const loading = ref(false);
const auth = useAuthStore();
const router = useRouter();
const route = useRoute();

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    await auth.login(email.value, password.value);
    const redirect = route.query.redirect || "/";
    router.push(typeof redirect === "string" ? redirect : "/");
  } catch (e) {
    error.value = e.response?.data?.detail || "Ошибка входа";
  } finally {
    loading.value = false;
  }
}
</script>
