import axios from "axios";

const http = axios.create({
  baseURL: "/api/v1",
  timeout: 15000
});

function withCsv(params = {}) {
  const next = { ...params };
  Object.keys(next).forEach((key) => {
    if (Array.isArray(next[key])) {
      next[key] = next[key].join(",");
    }
    if (next[key] === "" || next[key] === null || next[key] === undefined) {
      delete next[key];
    }
  });
  return next;
}

export function listDictionary(dictType, params = {}) {
  return http.get(`/dictionaries/${dictType}`, { params });
}

export function createDictionary(dictType, payload) {
  return http.post(`/dictionaries/${dictType}`, payload);
}

export function updateDictionary(dictType, id, payload) {
  return http.put(`/dictionaries/${dictType}/${id}`, payload);
}

export function deleteDictionary(dictType, id) {
  return http.delete(`/dictionaries/${dictType}/${id}`);
}

export function parseCodes(payload) {
  return http.post("/parse", payload);
}

export function createQualityRecord(payload) {
  return http.post("/quality-records", payload);
}

export function createQualityRecordWithPhoto(formData) {
  return http.post("/quality-records/upload", formData, {
    headers: { "Content-Type": "multipart/form-data" }
  });
}

export function listQualityRecords(params = {}) {
  return http.get("/quality-records", { params: withCsv(params) });
}

export function deleteQualityRecord(id) {
  return http.delete(`/quality-records/${id}`);
}

export function getQualityRecordFilterOptions() {
  return http.get("/quality-records/filter-options");
}

export function getMonthlySummary(year, filters = {}) {
  return http.get("/dashboard/monthly-summary", {
    params: withCsv({ year, ...filters })
  });
}

export function getYearlySummary(startYear, endYear, filters = {}) {
  return http.get("/dashboard/yearly-summary", {
    params: withCsv({ start_year: startYear, end_year: endYear, ...filters })
  });
}

export function getMonthlyPpm(year, filters = {}) {
  return http.get("/dashboard/monthly-ppm", {
    params: withCsv({ year, ...filters })
  });
}

export function getRangeSummary(params = {}) {
  return http.get("/dashboard/range-summary", { params: withCsv(params) });
}

export function getRangePpm(params = {}) {
  return http.get("/dashboard/range-ppm", { params: withCsv(params) });
}

export function listProductionOutputs(params = {}) {
  return http.get("/production-outputs", { params: withCsv(params) });
}

export function createProductionOutput(payload) {
  return http.post("/production-outputs", payload);
}

export function updateProductionOutput(id, payload) {
  return http.put(`/production-outputs/${id}`, payload);
}

export function deleteProductionOutput(id) {
  return http.delete(`/production-outputs/${id}`);
}
