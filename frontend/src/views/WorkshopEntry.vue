<template>
  <el-card style="max-width: 980px; margin: 0 auto">
    <template #header>
      <div style="font-size: 24px; font-weight: 700">{{ t('workshop.title') }}</div>
    </template>

    <el-form label-position="top" :model="form">
      <el-row :gutter="16">
        <el-col :span="8">
          <el-form-item :label="t('workshop.detectedDate')">
            <el-date-picker
              v-model="form.detected_date"
              type="date"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
              style="width: 100%"
            />
          </el-form-item>
        </el-col>
        <el-col :span="8">
          <el-form-item :label="t('workshop.upperCode')">
            <el-input v-model="form.upper_code" size="large" :placeholder="t('workshop.upperCodePlaceholder')" />
          </el-form-item>
        </el-col>
        <el-col :span="8">
          <el-form-item :label="t('workshop.lowerCode')">
            <el-input v-model="form.lower_code" size="large" :placeholder="t('workshop.lowerCodePlaceholder')" />
          </el-form-item>
        </el-col>
      </el-row>

      <el-row :gutter="16">
        <el-col :span="8">
          <el-form-item :label="t('workshop.operator')">
            <el-input v-model="form.operator_name" size="large" :placeholder="t('workshop.operatorPlaceholder')" />
          </el-form-item>
        </el-col>
        <el-col :span="16">
          <el-form-item :label="t('workshop.photo')">
            <el-upload
              ref="uploadRef"
              :auto-upload="false"
              :limit="1"
              accept="image/*"
              :on-change="onPhotoChange"
              :on-remove="onPhotoRemove"
            >
              <el-button>{{ t('workshop.selectPhoto') }}</el-button>
              <template #tip>
                <div style="font-size: 12px; color: #909399; margin-top: 6px">
                  {{ t('workshop.photoTip') }}
                </div>
              </template>
            </el-upload>
          </el-form-item>
        </el-col>
      </el-row>
    </el-form>

    <div style="font-size: 16px; font-weight: 600; margin-bottom: 12px">{{ t('workshop.defectType') }}</div>
    <el-space wrap>
      <el-button
        v-for="item in defectTypes"
        :key="item.id"
        size="large"
        :type="form.defect_type_id === item.id ? 'primary' : 'default'"
        @click="form.defect_type_id = item.id"
      >
        {{ item.name }}
      </el-button>
    </el-space>

    <div style="margin-top: 24px">
      <el-button type="success" size="large" @click="submit">{{ t('workshop.submitAndParse') }}</el-button>
      <el-button size="large" @click="previewParse">{{ t('workshop.parseOnly') }}</el-button>
    </div>

    <el-card v-if="parsedCard" style="margin-top: 24px" shadow="never">
      <template #header>
        <strong>{{ t('workshop.parseResult') }}</strong>
      </template>
      <el-descriptions :column="2" border>
        <el-descriptions-item :label="t('workshop.parsedLine')">{{ parsedCard.parsed_line || parsedCard.production_line }}</el-descriptions-item>
        <el-descriptions-item v-if="parsedCard.parsed_battery_model || parsedCard.battery_model" :label="t('workshop.parsedBatteryModel')">
          {{ parsedCard.parsed_battery_model || parsedCard.battery_model }}
        </el-descriptions-item>
        <el-descriptions-item :label="t('workshop.parsedStation')">{{ parsedCard.parsed_station_no || parsedCard.station_no }}</el-descriptions-item>
        <el-descriptions-item :label="t('workshop.parsedTime')">
          {{ parsedCard.parsed_production_time || parsedCard.production_time }}
        </el-descriptions-item>
        <el-descriptions-item :label="t('workshop.parsedGrade')">{{ parsedCard.parsed_grade || parsedCard.grade }}</el-descriptions-item>
        <el-descriptions-item :label="t('workshop.specialStatus')">
          {{ parsedCard.parsed_special_status || parsedCard.special_status }}
        </el-descriptions-item>
        <el-descriptions-item v-if="parsedCard.photo_url" :label="t('workshop.sitePhoto')">
          <el-image :src="parsedCard.photo_url" style="width: 140px; height: 140px" fit="cover" />
        </el-descriptions-item>
        <el-descriptions-item v-if="parsedCard.suffix" :label="t('workshop.suffixTag')">
          <el-tag
            v-for="token in parsedCard.suffix_tokens || [parsedCard.suffix]"
            :key="token"
            type="warning"
            style="margin-right:4px"
          >
            {{ token }}
          </el-tag>
        </el-descriptions-item>
      </el-descriptions>
    </el-card>
  </el-card>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { ElMessage } from "element-plus";
import { useI18n } from "vue-i18n";
import { createQualityRecordWithPhoto, listDictionary, parseCodes } from "../api";

const { t } = useI18n();

const FORM_DEFAULTS = () => ({
  detected_date: new Date().toISOString().slice(0, 10),
  upper_code: "",
  lower_code: "",
  defect_type_id: null,
  operator_name: ""
});

const form = ref(FORM_DEFAULTS());

const defectTypes = ref([]);
const parsedCard = ref(null);
const photoFile = ref(null);
const uploadRef = ref(null);

async function loadDefectTypes() {
  const { data } = await listDictionary("defect-types", { enabled_only: true });
  defectTypes.value = data;
}

function onPhotoChange(uploadFile) {
  photoFile.value = uploadFile?.raw || null;
}

function onPhotoRemove() {
  photoFile.value = null;
}

async function previewParse() {
  if (!form.value.upper_code || !form.value.lower_code) {
    ElMessage.warning(t('workshop.warnFillCode'));
    return;
  }
  try {
    const { data } = await parseCodes({
      upper_code: form.value.upper_code,
      lower_code: form.value.lower_code
    });
    parsedCard.value = data;
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('workshop.parseFail'));
  }
}

async function submit() {
  if (!form.value.upper_code || !form.value.lower_code || !form.value.defect_type_id || !form.value.operator_name) {
    ElMessage.warning(t('workshop.warnFillAll'));
    return;
  }
  try {
    const body = new FormData();
    body.append("detected_date", form.value.detected_date);
    body.append("upper_code", form.value.upper_code);
    body.append("lower_code", form.value.lower_code);
    body.append("defect_type_id", String(form.value.defect_type_id));
    body.append("operator_name", form.value.operator_name);
    if (photoFile.value) {
      body.append("photo", photoFile.value);
    }
    const { data } = await createQualityRecordWithPhoto(body);
    parsedCard.value = data;
    ElMessage.success(t('workshop.submitSuccess'));
    form.value = FORM_DEFAULTS();
    photoFile.value = null;
    uploadRef.value?.clearFiles();
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('workshop.submitFail'));
  }
}

onMounted(async () => {
  try {
    await loadDefectTypes();
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || t('workshop.loadFail'));
  }
});
</script>
