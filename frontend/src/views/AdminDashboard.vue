<template>
  <el-space direction="vertical" fill :size="16" style="width: 100%">

    <!-- Filter bar -->
    <el-card>
      <template #header><strong>{{ t('dashboard.filterTitle') }}</strong></template>
      <el-row :gutter="12" align="bottom">
        <el-col :span="7">
          <el-form-item :label="t('dashboard.dateRange')">
            <el-date-picker
              v-model="filters.dateRange"
              type="daterange"
              :range-separator="t('common.to')"
              :start-placeholder="t('common.startDate')"
              :end-placeholder="t('common.endDate')"
              value-format="YYYY-MM-DD"
              style="width:100%"
            />
          </el-form-item>
        </el-col>
        <el-col :span="5">
          <el-form-item :label="t('dashboard.lineMulti')">
            <el-select v-model="filters.line_codes" multiple filterable collapse-tags style="width:100%">
              <el-option
                v-for="line in filterOptions.line_codes"
                :key="line.code"
                :label="`${line.code} - ${line.label}`"
                :value="line.code"
              />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="5">
          <el-form-item :label="t('dashboard.modelMulti')">
            <el-select v-model="filters.battery_models" multiple filterable collapse-tags style="width:100%">
              <el-option v-for="m in availableBatteryModels" :key="m" :label="m" :value="m" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="5">
          <el-form-item :label="t('dashboard.defectMulti')">
            <el-select v-model="filters.defect_type_ids" multiple filterable collapse-tags style="width:100%">
              <el-option v-for="d in filterOptions.defect_types" :key="d.id" :label="d.name" :value="d.id" />
            </el-select>
          </el-form-item>
        </el-col>
        <el-col :span="2">
          <el-button type="primary" style="margin-bottom:2px" @click="loadAll">{{ t('common.refresh') }}</el-button>
        </el-col>
      </el-row>
    </el-card>

    <!-- Charts row: 3 charts side by side -->
    <el-row :gutter="16">
      <el-col :span="10">
        <el-card>
          <template #header><strong>{{ t('dashboard.trendTitle') }}</strong></template>
          <div ref="trendRef" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="7">
        <el-card>
          <template #header><strong>{{ t('dashboard.pieTitle') }}</strong></template>
          <div ref="pieRef" style="height: 300px"></div>
        </el-card>
      </el-col>
      <el-col :span="7">
        <el-card>
          <template #header><strong>{{ t('dashboard.ppmTitle') }}</strong></template>
          <div ref="ppmRef" style="height: 300px"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- Quality history -->
    <el-card>
      <template #header><strong>{{ t('dashboard.historyTitle') }}</strong></template>
      <el-row :gutter="12">
        <el-col :span="6">
          <el-input v-model="history.keyword" :placeholder="t('dashboard.historySearch')" clearable />
        </el-col>
        <el-col :span="6">
          <el-date-picker
            v-model="history.dateRange"
            type="daterange"
            :range-separator="t('common.to')"
            :start-placeholder="t('common.startDate')"
            :end-placeholder="t('common.endDate')"
            value-format="YYYY-MM-DD"
            style="width:100%"
          />
        </el-col>
        <el-col :span="4">
          <el-select v-model="history.sort_by">
            <el-option :label="t('dashboard.sortRecordId')" value="id" />
            <el-option :label="t('dashboard.sortRecordTime')" value="record_time" />
            <el-option :label="t('dashboard.sortDetectedDate')" value="detected_date" />
            <el-option :label="t('dashboard.sortProductionTime')" value="parsed_production_time" />
          </el-select>
        </el-col>
        <el-col :span="3">
          <el-select v-model="history.sort_order">
            <el-option :label="t('common.desc')" value="desc" />
            <el-option :label="t('common.asc')" value="asc" />
          </el-select>
        </el-col>
        <el-col :span="2">
          <el-button type="primary" @click="loadHistory">{{ t('common.query') }}</el-button>
        </el-col>
      </el-row>

      <el-table :data="historyRows" border stripe style="margin-top:12px">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="detected_date" :label="t('dashboard.colDetectedDate')" width="110" />
        <el-table-column prop="upper_code" :label="t('dashboard.colUpperCode')" min-width="140" />
        <el-table-column prop="lower_code" :label="t('dashboard.colLowerCode')" width="100" />
        <el-table-column prop="parsed_line_code" :label="t('dashboard.colLine')" width="90" />
        <el-table-column prop="parsed_battery_model" :label="t('dashboard.colModel')" min-width="110" />
        <el-table-column prop="parsed_station_no" :label="t('dashboard.colStation')" width="70" />
        <el-table-column prop="parsed_grade" :label="t('dashboard.colGrade')" width="110" />
        <el-table-column prop="defect_type_name" :label="t('dashboard.colDefectType')" width="110" />
        <el-table-column prop="operator_name" :label="t('dashboard.colOperator')" width="100" />
        <el-table-column :label="t('common.photo')" width="90">
          <template #default="scope">
            <el-image
              v-if="scope.row.photo_url"
              :src="scope.row.photo_url"
              :preview-src-list="[scope.row.photo_url]"
              preview-teleported
              :z-index="9999"
              style="width:50px;height:50px"
              fit="cover"
            />
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="record_time" :label="t('dashboard.colRecordTime')" min-width="160" />
        <el-table-column :label="t('common.actions')" width="90" fixed="right">
          <template #default="scope">
            <el-button type="danger" link @click="removeHistory(scope.row.id)">{{ t('common.delete') }}</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- Production outputs -->
    <el-card>
      <template #header>
        <div style="display:flex;justify-content:space-between;align-items:center">
          <strong>{{ t('dashboard.productionTitle') }}</strong>
          <el-button type="primary" @click="openProductionDialog()">{{ t('dashboard.addProduction') }}</el-button>
        </div>
      </template>
      <el-row :gutter="12">
        <el-col :span="4">
          <el-input-number v-model="productionFilter.year" :min="2000" :max="2100" style="width:100%" />
        </el-col>
        <el-col :span="4">
          <el-select v-model="productionFilter.month" clearable :placeholder="t('common.month')">
            <el-option v-for="m in 12" :key="m" :label="`${m}${t('common.month')}`" :value="m" />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-select v-model="productionFilter.line_codes" multiple filterable collapse-tags :placeholder="t('dashboard.lineRequired')">
            <el-option
              v-for="line in filterOptions.line_codes"
              :key="line.code"
              :label="`${line.code} - ${line.label}`"
              :value="line.code"
            />
          </el-select>
        </el-col>
        <el-col :span="6">
          <el-input v-model="productionFilter.keyword" clearable :placeholder="t('dashboard.searchProduction')" />
        </el-col>
        <el-col :span="2">
          <el-button type="primary" @click="loadProductionOutputs">{{ t('common.query') }}</el-button>
        </el-col>
      </el-row>

      <el-table :data="productionRows" border stripe style="margin-top:12px">
        <el-table-column prop="year" :label="t('dashboard.colYear')" width="80" />
        <el-table-column prop="month" :label="t('dashboard.colMonth')" width="70" />
        <el-table-column prop="line_code" :label="t('dashboard.colLineCode')" width="100" />
        <el-table-column prop="line_desc" :label="t('dashboard.colLineDesc')" width="140" />
        <el-table-column prop="battery_model" :label="t('dashboard.colModel')" width="130" />
        <el-table-column prop="output_qty" :label="t('dashboard.colOutput')" width="100" />
        <el-table-column prop="note" :label="t('common.note')" min-width="160" />
        <el-table-column prop="updated_at" :label="t('common.updatedAt')" min-width="160" />
        <el-table-column :label="t('common.actions')" width="130" fixed="right">
          <template #default="scope">
            <el-button link @click="openProductionDialog(scope.row)">{{ t('common.edit') }}</el-button>
            <el-button type="danger" link @click="removeProduction(scope.row.id)">{{ t('common.delete') }}</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
  </el-space>

  <!-- Production dialog -->
  <el-dialog
    v-model="productionDialogVisible"
    :title="editingProductionId ? t('dashboard.editProduction') : t('dashboard.addProduction')"
    width="520px"
  >
    <el-form :model="productionForm" label-width="120px">
      <el-form-item :label="t('dashboard.yearLabel')">
        <el-input-number v-model="productionForm.year" :min="2000" :max="2100" style="width:100%" />
      </el-form-item>
      <el-form-item :label="t('dashboard.monthLabel')">
        <el-input-number v-model="productionForm.month" :min="1" :max="12" style="width:100%" />
      </el-form-item>
      <el-form-item :label="t('dashboard.lineRequired')" required>
        <el-select
          v-model="productionForm.line_code"
          filterable
          :placeholder="t('dashboard.selectLine')"
          style="width:100%"
          @change="onProductionLineChange"
        >
          <el-option
            v-for="line in filterOptions.line_codes"
            :key="line.code"
            :label="`${line.code} - ${line.label}`"
            :value="line.code"
          />
        </el-select>
      </el-form-item>
      <el-form-item :label="t('dashboard.lineDesc')">
        <el-input v-model="productionForm.line_desc" disabled :placeholder="t('common.autoFill')" />
      </el-form-item>
      <el-form-item :label="t('dashboard.modelLabel')">
        <el-input v-model="productionForm.battery_model" disabled :placeholder="t('common.autoFill')" />
      </el-form-item>
      <el-form-item :label="t('dashboard.outputQty')">
        <el-input-number v-model="productionForm.output_qty" :min="0" style="width:100%" />
      </el-form-item>
      <el-form-item :label="t('common.note')">
        <el-input v-model="productionForm.note" type="textarea" :rows="2" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-space>
        <el-button @click="productionDialogVisible = false">{{ t('common.cancel') }}</el-button>
        <el-button type="primary" @click="saveProduction">{{ t('common.save') }}</el-button>
      </el-space>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import { ElMessage, ElMessageBox } from "element-plus";
import { useI18n } from "vue-i18n";
import * as echarts from "echarts";
import {
  createProductionOutput,
  deleteProductionOutput,
  deleteQualityRecord,
  getRangePpm,
  getRangeSummary,
  getQualityRecordFilterOptions,
  listProductionOutputs,
  listQualityRecords,
  updateProductionOutput
} from "../api";

const { t } = useI18n();

// Default date range: start of current year → today
function defaultDateRange() {
  const today = new Date().toISOString().slice(0, 10);
  const startOfYear = `${today.slice(0, 4)}-01-01`;
  return [startOfYear, today];
}

const filters = reactive({
  dateRange: defaultDateRange(),
  line_codes: [],
  battery_models: [],
  defect_type_ids: []
});

const filterOptions = reactive({
  defect_types: [],
  line_codes: [],       // [{ code, label, battery_model }]
  battery_models: [],   // all models (fallback)
  station_nos: []
});

// Line code → full mapping for auto-fill
const lineMappingMap = reactive({});

// Computed: battery models available for the selected lines
// If no lines selected → show all models; otherwise show only models from selected lines
const availableBatteryModels = computed(() => {
  if (!filters.line_codes.length) return filterOptions.battery_models;
  const models = new Set();
  filters.line_codes.forEach((code) => {
    const info = lineMappingMap[code];
    if (info?.battery_model) models.add(info.battery_model);
  });
  return [...models].sort();
});

// When selected lines change, remove battery_models that are no longer available
watch(availableBatteryModels, (newModels) => {
  filters.battery_models = filters.battery_models.filter((m) => newModels.includes(m));
});

const history = reactive({
  keyword: "",
  dateRange: [],
  sort_by: "id",
  sort_order: "desc"
});
const historyRows = ref([]);

const productionRows = ref([]);
const productionFilter = reactive({
  year: new Date().getFullYear(),
  month: null,
  line_codes: [],
  keyword: ""
});
const productionDialogVisible = ref(false);
const editingProductionId = ref(null);
const productionForm = reactive({
  year: new Date().getFullYear(),
  month: new Date().getMonth() + 1,
  line_code: "",
  line_desc: "",
  battery_model: "",
  output_qty: 0,
  note: ""
});

const trendRef = ref(null);
const pieRef = ref(null);
const ppmRef = ref(null);
let trendChart = null;
let pieChart = null;
let ppmChart = null;

// Debounce helper
let _autoRefreshTimer = null;
function scheduleAutoRefresh() {
  clearTimeout(_autoRefreshTimer);
  _autoRefreshTimer = setTimeout(() => {
    loadAll();
  }, 600);
}

// Auto-refresh when any filter changes
watch(
  () => [
    filters.dateRange,
    [...filters.line_codes],
    [...filters.battery_models],
    [...filters.defect_type_ids]
  ],
  () => scheduleAutoRefresh(),
  { deep: true }
);

async function loadFilterOptions() {
  const { data } = await getQualityRecordFilterOptions();
  filterOptions.defect_types = data.defect_types || [];
  filterOptions.line_codes = data.line_codes || [];
  filterOptions.battery_models = data.battery_models || [];
  filterOptions.station_nos = data.station_nos || [];
  // Build code → info map for production form auto-fill
  filterOptions.line_codes.forEach((l) => {
    lineMappingMap[l.code] = l;
  });
}

function onProductionLineChange(code) {
  const info = lineMappingMap[code];
  if (info) {
    productionForm.line_desc = info.label || "";
    productionForm.battery_model = info.battery_model || "";
  }
}

async function loadCharts() {
  const startDate = filters.dateRange?.[0];
  const endDate = filters.dateRange?.[1];
  if (!startDate || !endDate) return;

  const [{ data: summaryRows }, { data: ppmRows }] = await Promise.all([
    getRangeSummary({
      start_date: startDate,
      end_date: endDate,
      line_codes: filters.line_codes,
      battery_models: filters.battery_models,
      defect_type_ids: filters.defect_type_ids
    }),
    getRangePpm({
      start_date: startDate,
      end_date: endDate,
      line_codes: filters.line_codes,
      battery_models: filters.battery_models
    })
  ]);

  // Build sorted list of year-months in range
  const ymSet = new Set(summaryRows.map((r) => r.year_month));
  const ymList = [...ymSet].sort();

  // Build defect name list
  const defectNames = [...new Set(summaryRows.map((r) => r.defect_name))].sort();

  // Trend line chart: series per defect type
  const trendSeries = defectNames.map((name) => ({
    name,
    type: "line",
    smooth: true,
    data: ymList.map((ym) => {
      const row = summaryRows.find((r) => r.year_month === ym && r.defect_name === name);
      return row ? row.count : 0;
    })
  }));

  trendChart.setOption({
    tooltip: { trigger: "axis" },
    legend: { type: "scroll", bottom: 0 },
    grid: { bottom: 50 },
    xAxis: { type: "category", data: ymList, axisLabel: { rotate: 30 } },
    yAxis: { type: "value", minInterval: 1 },
    series: trendSeries.length ? trendSeries : [{ type: "line", data: [] }]
  }, true);

  // Pie chart: total per defect type
  const pieTotals = defectNames.map((name) => ({
    name,
    value: summaryRows.filter((r) => r.defect_name === name).reduce((s, r) => s + r.count, 0)
  }));
  pieChart.setOption({
    tooltip: { trigger: "item", formatter: "{b}: {c} ({d}%)" },
    legend: { type: "scroll", bottom: 0 },
    series: [{
      type: "pie",
      radius: ["35%", "65%"],
      center: ["50%", "46%"],
      data: pieTotals.filter((p) => p.value > 0),
      label: { formatter: "{b}\n{c}" }
    }]
  }, true);

  // PPM line chart
  const ppmYmSet = new Set(ppmRows.map((r) => r.year_month));
  const ppmYmList = [...ppmYmSet].sort();
  const ppmSeriesMap = {};
  ppmRows.forEach((row) => {
    const key = row.battery_model ? `${row.line_code}-${row.battery_model}` : row.line_code;
    if (!ppmSeriesMap[key]) ppmSeriesMap[key] = {};
    ppmSeriesMap[key][row.year_month] = Number(row.ppm);
  });
  const ppmSeries = Object.keys(ppmSeriesMap).map((key) => ({
    name: key,
    type: "line",
    smooth: true,
    data: ppmYmList.map((ym) => ppmSeriesMap[key][ym] ?? 0)
  }));
  ppmChart.setOption({
    tooltip: { trigger: "axis" },
    legend: { type: "scroll", bottom: 0 },
    grid: { bottom: 50 },
    xAxis: { type: "category", data: ppmYmList, axisLabel: { rotate: 30 } },
    yAxis: { type: "value", name: "PPM" },
    series: ppmSeries.length ? ppmSeries : [{ type: "line", data: [] }]
  }, true);
}

async function loadHistory() {
  const start_date = history.dateRange?.[0] || undefined;
  const end_date = history.dateRange?.[1] || undefined;
  const { data } = await listQualityRecords({
    start_date,
    end_date,
    line_codes: filters.line_codes,
    battery_models: filters.battery_models,
    defect_type_ids: filters.defect_type_ids,
    keyword: history.keyword,
    sort_by: history.sort_by,
    sort_order: history.sort_order,
    limit: 10000
  });
  historyRows.value = data;
}

async function removeHistory(id) {
  try {
    await ElMessageBox.confirm(t('dashboard.deleteHistoryConfirm'), t('dict.confirm'), { type: "warning" });
    await deleteQualityRecord(id);
    ElMessage.success(t('dashboard.deleteSuccess'));
    await loadHistory();
    await loadCharts();
  } catch (error) {
    const action = typeof error === "string" ? error : error?.action;
    if (action !== "cancel" && action !== "close") {
      ElMessage.error(error.response?.data?.detail || t('dashboard.deleteFail'));
    }
  }
}

async function loadProductionOutputs() {
  const { data } = await listProductionOutputs({
    year: productionFilter.year,
    month: productionFilter.month || undefined,
    line_codes: productionFilter.line_codes,
    keyword: productionFilter.keyword,
    sort_by: "year",
    sort_order: "desc",
    limit: 1000
  });
  productionRows.value = data;
}

function openProductionDialog(row = null) {
  editingProductionId.value = row?.id || null;
  productionForm.year = row?.year ?? new Date().getFullYear();
  productionForm.month = row?.month ?? (new Date().getMonth() + 1);
  productionForm.line_code = row?.line_code ?? "";
  productionForm.line_desc = row?.line_desc ?? "";
  productionForm.battery_model = row?.battery_model ?? "";
  productionForm.output_qty = row?.output_qty ?? 0;
  productionForm.note = row?.note ?? "";
  productionDialogVisible.value = true;
}

async function saveProduction() {
  try {
    if (!productionForm.line_code) {
      ElMessage.warning(t('dashboard.lineRequired_msg'));
      return;
    }
    const payload = {
      year: Number(productionForm.year),
      month: Number(productionForm.month),
      line_code: productionForm.line_code,
      line_desc: productionForm.line_desc || null,
      battery_model: productionForm.battery_model || null,
      output_qty: Number(productionForm.output_qty),
      note: productionForm.note || null
    };
    if (editingProductionId.value) {
      await updateProductionOutput(editingProductionId.value, payload);
    } else {
      await createProductionOutput(payload);
    }
    productionDialogVisible.value = false;
    ElMessage.success(t('dashboard.saveSuccess'));
    await loadProductionOutputs();
    await loadCharts();
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('dashboard.saveFail'));
  }
}

async function removeProduction(id) {
  try {
    await ElMessageBox.confirm(t('dashboard.deleteProductionConfirm'), t('dict.confirm'), { type: "warning" });
    await deleteProductionOutput(id);
    ElMessage.success(t('dashboard.deleteSuccess'));
    await loadProductionOutputs();
    await loadCharts();
  } catch (error) {
    const action = typeof error === "string" ? error : error?.action;
    if (action !== "cancel" && action !== "close") {
      ElMessage.error(error.response?.data?.detail || t('dashboard.deleteFail'));
    }
  }
}

async function loadAll() {
  try {
    await Promise.all([loadCharts(), loadHistory(), loadProductionOutputs()]);
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('dashboard.loadFail'));
  }
}

onMounted(async () => {
  trendChart = echarts.init(trendRef.value);
  pieChart = echarts.init(pieRef.value);
  ppmChart = echarts.init(ppmRef.value);
  window.addEventListener("resize", () => {
    trendChart?.resize();
    pieChart?.resize();
    ppmChart?.resize();
  });
  try {
    await loadFilterOptions();
    await loadAll();
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('dashboard.initFail'));
  }
});

onBeforeUnmount(() => {
  clearTimeout(_autoRefreshTimer);
  trendChart?.dispose();
  pieChart?.dispose();
  ppmChart?.dispose();
});
</script>
