<template>
  <div class="min-h-screen flex flex-col">
    <header class="border-b border-slate-200 bg-white">
      <div class="mx-auto flex max-w-5xl items-center justify-between gap-4 px-4 py-3">
        <nav class="flex flex-wrap items-center gap-4 text-sm font-medium text-slate-700">
          <router-link class="hover:text-slate-900" to="/">Записи</router-link>
          <router-link
            v-if="auth.isAdmin"
            class="hover:text-slate-900"
            to="/categories"
          >
            Категории
          </router-link>
          <router-link v-if="auth.isAdmin" class="hover:text-slate-900" to="/users">
            Пользователи
          </router-link>
        </nav>
        <div class="flex items-center gap-3 text-sm">
          <span v-if="auth.user" class="text-slate-500">
            {{ auth.user.email }}
            <span
              class="ml-1 rounded-full px-2 py-0.5 text-xs font-semibold"
              :class="
                auth.isAdmin
                  ? 'bg-amber-100 text-amber-900'
                  : 'bg-slate-200 text-slate-800'
              "
            >
              {{ auth.user.role }}
            </span>
          </span>
          <button
            type="button"
            class="rounded-md border border-slate-300 bg-white px-3 py-1.5 text-slate-700 hover:bg-slate-50"
            @click="onLogout"
          >
            Выйти
          </button>
        </div>
      </div>
    </header>
    <main class="mx-auto w-full max-w-5xl flex-1 px-4 py-8">
      <router-view />
    </main>
  </div>
</template>

<script setup>
import { useRouter } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const router = useRouter();

function onLogout() {
  auth.logout();
  router.push({ name: "login" });
}
</script>
