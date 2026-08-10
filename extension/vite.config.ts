import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import { resolve } from "path";
import { copyFileSync, mkdirSync, existsSync } from "fs";

function copyExtensionAssets(): Plugin {
  return {
    name: "copy-extension-assets",
    closeBundle() {
      const dist = resolve(__dirname, "dist");
      if (!existsSync(dist)) mkdirSync(dist, { recursive: true });

      copyFileSync(
        resolve(__dirname, "manifest.json"),
        resolve(dist, "manifest.json"),
      );

      const iconsDir = resolve(__dirname, "public/icons");
      const distIcons = resolve(dist, "icons");
      if (!existsSync(distIcons)) mkdirSync(distIcons, { recursive: true });

      for (const size of ["16", "48", "128"]) {
        copyFileSync(
          resolve(iconsDir, `icon${size}.png`),
          resolve(distIcons, `icon${size}.png`),
        );
      }
    },
  };
}

const contentEntry = resolve(__dirname, "src/content/contentScript.tsx");
const backgroundEntry = resolve(__dirname, "src/background/serviceWorker.ts");

export default defineConfig(({ mode }) => {
  const isContent = mode === "content";

  return {
    plugins: [react(), ...(isContent ? [] : [copyExtensionAssets()])],
    build: {
      outDir: "dist",
      emptyOutDir: isContent,
      rollupOptions: {
        input: isContent
          ? { content: contentEntry }
          : { background: backgroundEntry },
        output: {
          entryFileNames: isContent ? "content.js" : "background.js",
          format: isContent ? "iife" : "es",
          inlineDynamicImports: true,
        },
      },
    },
  };
});
