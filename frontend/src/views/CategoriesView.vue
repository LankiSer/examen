<template>
  <div>
    <h1 class="text-2xl font-semibold text-slate-900">Категории</h1>
    <p class="text-sm text-slate-500">Только администратор (CRUD на бэкенде тоже защищён).</p>

    <form
      class="mt-6 flex max-w-xl flex-col gap-2 rounded-lg border border-slate-200 bg-white p-4 shadow-sm sm:flex-row sm:items-end"
      @submit.prevent="createCat"
    >
      <div class="flex-1">
        <label class="text-xs font-medium text-slate-600">Новая категория</label>
        <input
          v-model="name"
          required
          class="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
        />
      </div>
      <button
        type="submit"
        class="rounded-md bg-slate-900 px-4 py-2 text-sm font-medium text-white hover:bg-slate-800"
      >
        Добавить
      </button>
    </form>

    <p v-if="err" class="mt-4 text-sm text-red-600">{{ err }}</p>

    <ul class="mt-6 divide-y divide-slate-200 rounded-lg border border-slate-200 bg-white shadow-sm">
      <li v-for="c in list" :key="c.id" class="flex items-center justify-between gap-2 p-4">
        <span class="font-medium">{{ c.name }}</span>
        <div class="flex gap-2">
          <button
            type="button"
            class="text-xs text-slate-700 underline"
            @click="rename(c)"
          >
            Переименовать
          </button>
          <button
            type="button"
            class="text-xs text-red-700 underline"
            @click="remove(c.id)"
          >
            Удалить
          </button>
        </div>
      </li>
    </ul>
  </div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import api from "@/api";

const list = ref([]);
const name = ref("");
const err = ref("");

async function load() {
  err.value = "";
  const { data } = await api.get("/categories/");
  list.value = data;
}

async function createCat() {
  err.value = "";
  try {
    await api.post("/categories/", { name: name.value });
    name.value = "";
    await load();
  } catch (e) {
    err.value = e.response?.data?.detail || "Ошибка";
  }
}

async function rename(c) {
  const n = prompt("Новое имя", c.name);
  if (!n || n === c.name) return;
  try {
    await api.patch(`/categories/${c.id}`, { name: n });
    await load();
  } catch (e) {
    err.value = e.response?.data?.detail || "Ошибка";
  }
}

async function remove(id) {
  if (!confirm("Удалить категорию (если нет записей)?")) return;
  try {
    await api.delete(`/categories/${id}`);
    await load();
  } catch (e) {
    err.value = e.response?.data?.detail || "Ошибка";
  }
}

onMounted(load);
</script>
