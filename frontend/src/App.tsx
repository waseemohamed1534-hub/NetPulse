import { useCallback, useEffect, useState } from "react";
import type { FormEvent } from "react";
import {
  createDevice,
  getHealth,
  listAlerts,
  listDevices,
  updateDeviceStatus,
} from "./api/devices";
import type { Alert, Device, DeviceStatus, DeviceType } from "./api/devices";
import "./App.css";

const emptyForm = {
  device_id: "",
  name: "",
  device_type: "router" as DeviceType,
  ip_address: "",
  location: "",
};

const errorMessage = (e: unknown) => (e instanceof Error ? e.message : "Unexpected error");

function HealthBadge() {
  const [state, setState] = useState<"loading" | "ok" | "down">("loading");

  useEffect(() => {
    getHealth()
      .then(() => setState("ok"))
      .catch(() => setState("down"));
  }, []);

  const label = { loading: "Checking...", ok: "Backend online", down: "Backend unreachable" }[state];
  return <span className={`badge badge-${state}`}>{label}</span>;
}

export default function App() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState(emptyForm);
  const [submitting, setSubmitting] = useState(false);

  const refresh = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [d, a] = await Promise.all([listDevices(), listAlerts()]);
      setDevices(d);
      setAlerts(a);
    } catch (e) {
      setError(errorMessage(e));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refresh();
  }, [refresh]);

  async function onSubmit(e: FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      await createDevice({ ...form, location: form.location || null });
      setForm(emptyForm);
      await refresh();
    } catch (err) {
      setError(errorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  async function toggleStatus(device: Device) {
    const next: DeviceStatus = device.status === "online" ? "offline" : "online";
    setError(null);
    try {
      await updateDeviceStatus(device.device_id, next);
      await refresh();
    } catch (e) {
      setError(errorMessage(e));
    }
  }

  return (
    <main className="container">
      <header>
        <h1>NetPulse</h1>
        <HealthBadge />
      </header>

      {error && <p className="error" role="alert">{error}</p>}

      <section>
        <h2>Register device</h2>
        <form onSubmit={onSubmit} className="form">
          <input required placeholder="Device ID" value={form.device_id}
            onChange={(e) => setForm({ ...form, device_id: e.target.value })} />
          <input required placeholder="Name" value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })} />
          <select value={form.device_type}
            onChange={(e) => setForm({ ...form, device_type: e.target.value as DeviceType })}>
            <option value="router">router</option>
            <option value="switch">switch</option>
            <option value="server">server</option>
          </select>
          <input required placeholder="IPv4 address" pattern="^(\d{1,3}\.){3}\d{1,3}$"
            value={form.ip_address}
            onChange={(e) => setForm({ ...form, ip_address: e.target.value })} />
          <input placeholder="Location (optional)" value={form.location}
            onChange={(e) => setForm({ ...form, location: e.target.value })} />
          <button type="submit" disabled={submitting}>{submitting ? "Saving..." : "Add"}</button>
        </form>
      </section>

      <section>
        <h2>Devices</h2>
        {loading ? <p>Loading...</p> : devices.length === 0 ? <p>No devices yet.</p> : (
          <table>
            <thead>
              <tr><th>ID</th><th>Name</th><th>Type</th><th>IP</th><th>Location</th><th>Status (click to toggle)</th></tr>
            </thead>
            <tbody>
              {devices.map((d) => (
                <tr key={d.device_id}>
                  <td>{d.device_id}</td>
                  <td>{d.name}</td>
                  <td>{d.device_type}</td>
                  <td>{d.ip_address}</td>
                  <td>{d.location ?? "-"}</td>
                  <td>
                    <button onClick={() => void toggleStatus(d)}>{d.status}</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section>
        <h2>Alerts</h2>
        {loading ? <p>Loading...</p> : alerts.length === 0 ? <p>No alerts.</p> : (
          <ul>
            {alerts.map((a, i) => (
              <li key={`${a.device_id}-${a.timestamp}-${i}`}>
                <strong>{a.device_id}</strong>: {a.message}{" "}
                <small>({new Date(a.timestamp).toLocaleString()})</small>
              </li>
            ))}
          </ul>
        )}
      </section>
    </main>
  );
}
