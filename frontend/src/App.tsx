import { useEffect, useState } from "react";

type Device = {
  device_id: string;
  name: string;
  device_type: string;
  ip_address: string;
  status: string;
};

export default function App() {
  const [devices, setDevices] = useState<Device[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadDevices() {
      try {
        setLoading(true);
        setError("");
        const response = await fetch("/devices", { signal: controller.signal });
        if (!response.ok) {
          throw new Error(`Unable to load devices (${response.status})`);
        }
        const data: unknown = await response.json();
        if (!Array.isArray(data)) {
          throw new Error("The devices API returned an invalid response");
        }
        setDevices(data as Device[]);
      } catch (caught) {
        if (caught instanceof DOMException && caught.name === "AbortError") return;
        setError(caught instanceof Error ? caught.message : "Unable to load devices");
      } finally {
        setLoading(false);
      }
    }

    loadDevices();
    return () => controller.abort();
  }, []);

  const online = devices.filter((device) => device.status.toLowerCase() === "online").length;
  const offline = devices.filter((device) => device.status.toLowerCase() === "offline").length;

  return (
    <main className="dashboard">
      <header className="page-header">
        <div>
          <p className="eyebrow">Network Operations</p>
          <h1>NetPulse</h1>
        </div>
        <span className="live-badge">Live inventory</span>
      </header>

      {error && <div className="state state-error" role="alert">{error}</div>}

      <section className="summary" aria-label="Device summary">
        <article className="summary-card">
          <span>Total Devices</span>
          <strong>{loading ? "—" : devices.length}</strong>
        </article>
        <article className="summary-card online">
          <span>Online Devices</span>
          <strong>{loading ? "—" : online}</strong>
        </article>
        <article className="summary-card offline">
          <span>Offline Devices</span>
          <strong>{loading ? "—" : offline}</strong>
        </article>
      </section>

      <section className="inventory" aria-labelledby="inventory-heading">
        <h2 id="inventory-heading">Device Inventory</h2>
        {loading ? (
          <p className="state" role="status">Loading devices...</p>
        ) : !error && devices.length === 0 ? (
          <p className="state">No devices found.</p>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Name</th>
                  <th>Type</th>
                  <th>IP Address</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody>
                {devices.map((device) => (
                  <tr key={device.device_id}>
                    <td className="device-id">{device.device_id}</td>
                    <td>{device.name}</td>
                    <td>{device.device_type}</td>
                    <td>{device.ip_address}</td>
                    <td>
                      <span className={`status ${device.status.toLowerCase()}`}>
                        {device.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </main>
  );
}
