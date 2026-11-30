import { apiGet, apiPatch, apiPost } from "./client";

export type DeviceType = "router" | "switch" | "server";
export type DeviceStatus = "online" | "offline";

export interface Device {
  device_id: string;
  name: string;
  device_type: DeviceType;
  ip_address: string;
  status: DeviceStatus;
  location: string | null;
}

export interface DeviceCreate {
  device_id: string;
  name: string;
  device_type: DeviceType;
  ip_address: string;
  status?: DeviceStatus;
  location?: string | null;
}

export interface Alert {
  device_id: string;
  message: string;
  timestamp: string;
}

export const getHealth = () => apiGet<{ status: string }>("/health");
export const listDevices = () => apiGet<Device[]>("/devices");
export const createDevice = (device: DeviceCreate) => apiPost<Device>("/devices", device);
export const updateDeviceStatus = (deviceId: string, status: DeviceStatus) =>
  apiPatch<Device>(`/devices/${encodeURIComponent(deviceId)}/status`, { status });
export const listAlerts = () => apiGet<Alert[]>("/alerts");
