import { createRouter, createWebHistory } from "vue-router";
import WorkshopEntry from "../views/WorkshopEntry.vue";
import AdminDictionaries from "../views/AdminDictionaries.vue";
import AdminDashboard from "../views/AdminDashboard.vue";

const routes = [
  { path: "/", name: "workshop", component: WorkshopEntry },
  { path: "/admin/dictionaries", name: "dictionaries", component: AdminDictionaries },
  { path: "/admin/dashboard", name: "dashboard", component: AdminDashboard }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

export default router;
