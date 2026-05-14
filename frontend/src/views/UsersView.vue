<template>
  <div>
    <h1 class="text-2xl font-semibold text-slate-900">Пользователи</h1>
    <p class="text-sm text-slate-500">Список и удаление — только для admin.</p>

    <p v-if="err" class="mt-4 text-sm text-red-600">{{ err }}</p>

    <ul class="mt-6 divide-y divide-slate-200 rounded-lg border border-slate-200 bg-white shadow-sm">
      <li
        v-for="u in users"
        :key="u.id"
        class="flex items-center justify-between gap-2 p-4 text-sm"
      >
        <div>
          <span class="font-medium text-slate-900">{{ u.email }}</span>
          <span
            class="ml-2 rounded-full px-2 py-0.5 text-xs font-semibold"
            :class="u.role === 'admin' ? 'bg-amber-100 text-amber-900' : 'bg-slate-200 text-slate-800'"
          >
            {{ u.role }}
          </span>
        </div>
        <button
          v-if="u.id !== auth.user?.id"
          type="button"
          class="text-xs text-red-700 underline"
          @click="remove(u.id)"
        >
          Удалить
        </button>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "@/api";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const users = ref([]);
const err = ref("");

async function load() {
  err.value = "";
  const { data } = await api.get("/users/");
  users.value = data;
}

async function remove(id) {
  if (!confirm("Удалить пользователя и все его записи?")) return;
  try {
    await api.delete(`/users/${id}`);
    await load();
  } catch (e) {
    err.value = e.response?.data?.detail || "Ошибка";
  }
}

onMounted(load);
</script>
