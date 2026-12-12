import { fileURLToPath } from "node:url";
import { defineConfig } from "vite";

const proxy = {
  "/proizvodi": "http://127.0.0.1:8080",
  "/narudzbe": "http://127.0.0.1:8081",
  "/placanja": "http://127.0.0.1:8082",
};

function pratiServise(server) {
  server.middlewares.use("/status-servisa", async (_req, res) => {
    const statusi = await Promise.all(
      Object.entries(proxy).map(async ([ruta, adresa]) => {
        try {
          await fetch(adresa, {
            method: "HEAD",
            signal: AbortSignal.timeout(1500),
          });
          return [ruta, true];
        } catch {
          return [ruta, false];
        }
      }),
    );
    res.writeHead(200, {
      "Content-Type": "application/json",
      "Cache-Control": "no-store",
    });
    res.end(JSON.stringify(Object.fromEntries(statusi)));
  });
}

export default defineConfig({
  plugins: [
    {
      name: "status-servisa",
      configureServer: pratiServise,
      configurePreviewServer: pratiServise,
    },
  ],
  resolve: { alias: { "@": fileURLToPath(new URL(".", import.meta.url)) } },
  server: {
    port: 5174,
    host: "127.0.0.1",
    proxy,
  },
});
