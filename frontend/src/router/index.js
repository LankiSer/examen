import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth";

const routes = [
  {
    path: "/login",
    name: "login",
    component: () => import("@/views/LoginView.vue"),
    meta: { guest: true },
  },
  {
    path: "/register",
    name: "register",
    component: () => import("@/views/RegisterView.vue"),
    meta: { guest: true },
  },
  {
    path: "/",
    component: () => import("@/views/LayoutShell.vue"),
    meta: { requiresAuth: true },
    children: [
      {
        path: "",
        name: "items",
        component: () => import("@/views/ItemsView.vue"),
      },
      {
        path: "categories",
        name: "categories",
        component: () => import("@/views/CategoriesView.vue"),
        meta: { roles: ["admin"] },
      },
      {
        path: "users",
        name: "users",
        component: () => import("@/views/UsersView.vue"),
        meta: { roles: ["admin"] },
      },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

router.beforeEach(async (to, _from, next) => {
  const auth = useAuthStore();
  if (auth.token && !auth.user) {
    try {
      await auth.fetchMe();
    } catch {
      auth.logout();
    }
  }
  if (to.meta.requiresAuth && !auth.isAuthenticated) {
    return next({ name: "login", query: { redirect: to.fullPath } });
  }
  if (to.meta.guest && auth.isAuthenticated) {
    return next({ name: "items" });
  }
  const allowed = to.meta.roles;
  if (allowed?.length && !allowed.includes(auth.user?.role)) {
    return next({ name: "items" });
  }
  next();
});

export default router;
