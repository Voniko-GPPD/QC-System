<template>
  <el-container style="min-height: 100vh">
    <el-header style="display: flex; align-items: center; gap: 24px">
      <div style="font-size: 20px; font-weight: 700; white-space: nowrap">{{ t('app.title') }}</div>
      <el-menu :default-active="activeMenu" mode="horizontal" router style="flex:1; border-bottom:none; min-width:0">
        <el-menu-item index="/">{{ t('app.nav.workshop') }}</el-menu-item>
        <el-menu-item index="/admin/dictionaries">{{ t('app.nav.dictionaries') }}</el-menu-item>
        <el-menu-item index="/admin/dashboard">{{ t('app.nav.dashboard') }}</el-menu-item>
      </el-menu>
      <el-button-group style="flex-shrink:0">
        <el-button :type="locale === 'zh' ? 'primary' : 'default'" size="small" @click="setLang('zh')">中文</el-button>
        <el-button :type="locale === 'vi' ? 'primary' : 'default'" size="small" @click="setLang('vi')">Tiếng Việt</el-button>
      </el-button-group>
    </el-header>
    <el-main style="background: #f5f7fa">
      <router-view />
    </el-main>
  </el-container>
</template>

<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";
import { useI18n } from "vue-i18n";

const { t, locale } = useI18n();
const route = useRoute();
const activeMenu = computed(() => route.path);

function setLang(lang) {
  locale.value = lang;
  localStorage.setItem("bqms_lang", lang);
}
</script>
