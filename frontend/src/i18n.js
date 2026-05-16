import { createI18n } from "vue-i18n";
import zh from "./locales/zh";
import vi from "./locales/vi";

const savedLang = localStorage.getItem("bqms_lang") || "zh";

const i18n = createI18n({
  legacy: false,
  locale: savedLang,
  fallbackLocale: "zh",
  messages: { zh, vi }
});

export default i18n;
