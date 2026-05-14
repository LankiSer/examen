<template>
  <div>
    <div class="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
      <div>
        <h1 class="text-2xl font-semibold text-slate-900">Записи</h1>
        <p class="text-sm text-slate-500">
          Связь: запись → категория и владелец (user). Обычный пользователь видит только свои.
        </p>
      </div>
    </div>

    <form
      class="mt-6 grid gap-3 rounded-lg border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-4"
      @submit.prevent="createItem"
    >
      <div class="sm:col-span-2">
        <label class="text-xs font-medium text-slate-600">Заголовок</label>
        <input
          v-model="form.title"
          required
          class="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
        />
      </div>
      <div>
        <label class="text-xs font-medium text-slate-600">Категория</label>
        <select
          v-model.number="form.category_id"
          required
          class="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
        >
          <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
        </select>
      </div>
      <div class="sm:col-span-2">
        <label class="text-xs font-medium text-slate-600">Описание</label>
        <textarea
          v-model="form.description"
          rows="2"
          class="mt-1 w-full rounded-md border border-slate-300 px-3 py-2 text-sm"
        />
      </div>
      <div class="flex items-end">
        <button
          type="submit"
          class="w-full rounded-md bg-slate-900 px-3 py-2 text-sm font-medium text-white hover:bg-slate-800"
        >
          Добавить
        </button>
      </div>
    </form>

    <p v-if="err" class="mt-4 text-sm text-red-600">{{ err }}</p>

    <ul class="mt-6 divide-y divide-slate-200 rounded-lg border border-slate-200 bg-white shadow-sm">
      <li v-for="it in items" :key="it.id" class="p-4">
        <div class="flex flex-col gap-2 sm:flex-row sm:items-start sm:justify-between">
          <div>
            <p class="font-medium text-slate-900">{{ it.title }}</p>
            <p class="text-sm text-slate-600">{{ it.description || "—" }}</p>
            <p class="mt-1 text-xs text-slate-500">
              Категория: {{ it.category?.name || it.category_id }}
              <span v-if="auth.isAdmin"> · владелец id: {{ it.owner_id }}</span>
            </p>
          </div>
          <div class="flex flex-wrap gap-2">
            <button
              type="button"
              class="rounded-md border border-slate-300 px-2 py-1 text-xs hover:bg-slate-50"
              @click="startEdit(it)"
            >
              Изменить
            </button>
            <button
              type="button"
              class="rounded-md border border-red-200 px-2 py-1 text-xs text-red-700 hover:bg-red-50"
              @click="remove(it.id)"
            >
              Удалить
            </button>
          </div>
        </div>
        <div
          v-if="editingId === it.id"
          class="mt-3 grid gap-2 rounded-md bg-slate-50 p-3 sm:grid-cols-3"
        >
          <input v-model="edit.title" class="rounded border border-slate-300 px-2 py-1 text-sm" />
          <select v-model.number="edit.category_id" class="rounded border border-slate-300 px-2 py-1 text-sm">
            <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
          </select>
          <div class="flex gap-2">
            <button
              type="button"
              class="flex-1 rounded bg-slate-900 px-2 py-1 text-xs text-white"
              @click="saveEdit(it.id)"
            >
              Сохранить
            </button>
            <button type="button" class="text-xs text-slate-600 underline" @click="editingId = null">
              Отмена
            </button>
          </div>
          <textarea
            v-model="edit.description"
            rows="2"
            class="sm:col-span-3 rounded border border-slate-300 px-2 py-1 text-sm"
          />
        </div>
      </li>
      <li v-if="!items.length" class="p-6 text-center text-sm text-slate-500">Пока нет записей</li>
    </ul>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from "vue";
import api from "@/api";
import { useAuthStore } from "@/stores/auth";

const auth = useAuthStore();
const items = ref([]);
const categories = ref([]);
const err = ref("");
const editingId = ref(null);
const form = reactive({ title: "", description: "", category_id: null });
const edit = reactive({ title: "", description: "", category_id: null });

async function load() {
  err.value = "";
  const [i, c] = await Promise.all([api.get("/items/"), api.get("/categories/")]);
  items.value = i.data;
  categories.value = c.data;
  if (form.category_id == null && c.data.length) {
    form.category_id = c.data[0].id;
  }
}

async function createItem() {
  err.value = "";
  await api.post("/items/", { ...form });
  form.title = "";
  form.description = "";
  await load();
}

function startEdit(it) {
  editingId.value = it.id;
  edit.title = it.title;
  edit.description = it.description || "";
  edit.category_id = it.category_id;
}

async function saveEdit(id) {
  await api.patch(`/items/${id}`, { ...edit });
  editingId.value = null;
  await load();
}

async function remove(id) {
  if (!confirm("Удалить запись?")) return;
  await api.delete(`/items/${id}`);
  await load();
}

onMounted(load);
</script>
