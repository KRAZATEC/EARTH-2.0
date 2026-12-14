import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import { viteStaticCopy } from "vite-plugin-static-copy";
const proxy = {
  "/v1": "http://127.0.0.1:8010",
  "/tiles": "http://127.0.0.1:8010",
};
export default defineConfig({
  plugins: [
    react(),
    viteStaticCopy({
      targets: [{ src: "node_modules/cesium/Build/Cesium/*", dest: "cesium" }],
    }),
  ],
  server: { proxy },
  preview: { proxy },
});
