<template>
  <el-card>
    <template #header>
      <div style="display: flex; justify-content: space-between; align-items: center">
        <span style="font-size: 18px; font-weight: 700">{{ t('dict.title') }}</span>
        <el-space wrap>
          <el-select v-model="selectedKey" style="width: 200px" @change="loadRows">
            <el-option v-for="opt in options" :key="opt.value" :label="opt.label" :value="opt.value" />
          </el-select>
          <el-button type="primary" @click="openCreate">{{ t('common.create') }}</el-button>
          <el-button type="success" :loading="exporting" @click="exportExcel">{{ t('common.export') }}</el-button>
          <el-button type="warning" @click="triggerImport">{{ t('common.import') }}</el-button>
          <input ref="fileInputRef" type="file" accept=".xlsx,.xls" style="display:none" @change="onFileSelected" />
        </el-space>
      </div>
    </template>

    <el-table :data="rows" border stripe>
      <el-table-column prop="id" :label="t('common.id')" width="70" align="center" />
      <el-table-column
        v-for="field in currentConfig.fields"
        :key="field.key"
        :prop="field.key"
        :label="t(`dict.fields.${field.key}`, field.label)"
      >
        <template #default="scope">
          <el-tag v-if="field.key === 'status'" :type="scope.row.status ? 'success' : 'info'">
            {{ scope.row.status ? t('common.enabled') : t('common.disabled') }}
          </el-tag>
          <span v-else>{{ scope.row[field.key] }}</span>
        </template>
      </el-table-column>
      <el-table-column :label="t('common.actions')" width="160" align="center">
        <template #default="scope">
          <el-space>
            <el-button size="small" @click="openEdit(scope.row)">{{ t('common.edit') }}</el-button>
            <el-button size="small" type="danger" @click="remove(scope.row.id)">{{ t('common.delete') }}</el-button>
          </el-space>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <!-- 导入结果弹窗 -->
  <el-dialog v-model="importResultVisible" :title="t('dict.importResult')" width="400px">
    <el-descriptions :column="1" border>
      <el-descriptions-item :label="t('dict.importAdded')">{{ importResult.imported }} {{ t('dict.importUnit') }}</el-descriptions-item>
      <el-descriptions-item :label="t('dict.importUpdated')">{{ importResult.updated }} {{ t('dict.importUnit') }}</el-descriptions-item>
      <el-descriptions-item :label="t('dict.importTotal')">{{ importResult.total }} {{ t('dict.importUnit') }}</el-descriptions-item>
    </el-descriptions>
    <template #footer>
      <el-button type="primary" @click="importResultVisible = false">{{ t('common.confirm') }}</el-button>
    </template>
  </el-dialog>

  <!-- 新增/编辑弹窗 -->
  <el-dialog v-model="dialogVisible" :title="dialogTitle" width="520px">
    <el-form :model="form" label-width="140px">
      <el-form-item
        v-for="field in currentConfig.fields"
        :key="field.key"
        :label="t(`dict.fields.${field.key}`, field.label)"
      >
        <el-switch v-if="field.key === 'status'" v-model="form[field.key]" />
        <el-input
          v-else
          v-model="form[field.key]"
          :type="field.type === 'number' ? 'number' : 'text'"
          :placeholder="t('dict.inputPlaceholder', { label: t(`dict.fields.${field.key}`, field.label) })"
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-space>
        <el-button @click="dialogVisible = false">{{ t('common.cancel') }}</el-button>
        <el-button type="primary" @click="save">{{ t('common.save') }}</el-button>
      </el-space>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { useI18n } from "vue-i18n";
import axios from "axios";
import { createDictionary, deleteDictionary, listDictionary, updateDictionary } from "../api";

const { t } = useI18n();

const configMap = {
  "line-mappings": {
    fields: [
      { key: "code" },
      { key: "line_desc" },
      { key: "battery_model" },
      { key: "status" }
    ]
  },
  "defect-types": {
    fields: [
      { key: "name" },
      { key: "status" }
    ]
  },
  "year-mappings": {
    fields: [
      { key: "code" },
      { key: "year_value", type: "number" },
      { key: "status" }
    ]
  },
  "month-mappings": {
    fields: [
      { key: "code" },
      { key: "month_value", type: "number" },
      { key: "status" }
    ]
  },
  "grade-mappings": {
    fields: [
      { key: "code" },
      { key: "grade_desc" },
      { key: "status" }
    ]
  },
  "suffix-mappings": {
    fields: [
      { key: "suffix_code" },
      { key: "status_desc" },
      { key: "status" }
    ]
  }
};

const options = computed(() =>
  Object.entries(configMap).map(([value]) => ({
    value,
    label: t(`dict.names.${value}`)
  }))
);

const selectedKey = ref("line-mappings");
const rows = ref([]);
const dialogVisible = ref(false);
const form = ref({});
const editingId = ref(null);
const exporting = ref(false);
const fileInputRef = ref(null);
const importResultVisible = ref(false);
const importResult = ref({ imported: 0, updated: 0, total: 0 });

const currentConfig = computed(() => configMap[selectedKey.value]);
const dialogTitle = computed(() =>
  editingId.value
    ? t('dict.editTitle', { name: t(`dict.names.${selectedKey.value}`) })
    : t('dict.createTitle', { name: t(`dict.names.${selectedKey.value}`) })
);

function initForm() {
  const next = {};
  currentConfig.value.fields.forEach((field) => {
    next[field.key] = field.key === "status" ? true : "";
  });
  form.value = next;
}

async function loadRows() {
  try {
    const { data } = await listDictionary(selectedKey.value);
    rows.value = data;
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('dict.loadFail'));
  }
}

function openCreate() {
  editingId.value = null;
  initForm();
  dialogVisible.value = true;
}

function openEdit(row) {
  editingId.value = row.id;
  form.value = { ...row };
  dialogVisible.value = true;
}

async function save() {
  try {
    const payload = { ...form.value };
    Object.keys(payload).forEach((key) => {
      if (typeof payload[key] === "string") payload[key] = payload[key].trim();
    });
    if (editingId.value) {
      await updateDictionary(selectedKey.value, editingId.value, payload);
    } else {
      await createDictionary(selectedKey.value, payload);
    }
    dialogVisible.value = false;
    ElMessage.success(t('dict.saveSuccess'));
    await loadRows();
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('dict.saveFail'));
  }
}

async function remove(id) {
  try {
    await ElMessageBox.confirm(t('dict.deleteConfirm'), t('dict.confirm'), { type: "warning" });
    await deleteDictionary(selectedKey.value, id);
    ElMessage.success(t('dict.deleteSuccess'));
    await loadRows();
  } catch (error) {
    const action = typeof error === "string" ? error : error?.action;
    if (action !== "cancel" && action !== "close") {
      ElMessage.error(error.response?.data?.detail || t('dict.deleteFail'));
    }
  }
}

async function exportExcel() {
  exporting.value = true;
  try {
    const resp = await axios.get(`/api/v1/dictionaries/${selectedKey.value}/export`, {
      responseType: "blob",
    });
    const contentDisposition = resp.headers["content-disposition"] || "";
    let filename = `${t(`dict.names.${selectedKey.value}`)}.xlsx`;
    const match = contentDisposition.match(/filename\*=UTF-8''(.+)/i);
    if (match) filename = decodeURIComponent(match[1]);

    const url = URL.createObjectURL(new Blob([resp.data]));
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
    ElMessage.success(t('dict.exportSuccess'));
  } catch {
    ElMessage.error(t('dict.exportFail'));
  } finally {
    exporting.value = false;
  }
}

function triggerImport() {
  if (fileInputRef.value) fileInputRef.value.value = "";
  fileInputRef.value?.click();
}

async function onFileSelected(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  const formData = new FormData();
  formData.append("file", file);
  try {
    const { data } = await axios.post(
      `/api/v1/dictionaries/${selectedKey.value}/import`,
      formData,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
    importResult.value = data;
    importResultVisible.value = true;
    await loadRows();
  } catch (error) {
    const detail = error.response?.data?.detail;
    if (Array.isArray(detail?.errors)) {
      ElMessage.error(`${t('dict.importFail')}：${detail.errors.join("；")}`);
    } else {
      ElMessage.error(typeof detail === "string" ? detail : t('dict.importFail'));
    }
  }
}

onMounted(loadRows);
</script>

