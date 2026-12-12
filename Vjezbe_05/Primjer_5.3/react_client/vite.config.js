import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";

const gateway = "http://127.0.0.1:8000";
const proxy = {
  "/proizvodi": gateway,
  "/narudzbe": gateway,
  "/placanja": gateway,
  "/ws/placanja": { target: gateway, ws: true },
};

export default defineConfig({
  resolve: { alias: { "@": fileURLToPath(new URL(".", import.meta.url)) } },
  server: { host: "127.0.0.1", port: 5176, proxy },
  preview: { host: "127.0.0.1", proxy },
});
