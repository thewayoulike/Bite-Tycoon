import tailwindcss from '@tailwindcss/vite';
import react from '@vitejs/plugin-react';
import fs from 'fs';
import path from 'path';
import {defineConfig, type ViteDevServer} from 'vite';

const htmlInputs = Object.fromEntries(
  Object.entries({
    main: path.resolve(__dirname, 'index.html'),
    saveSlots: path.resolve(__dirname, 'save-slots.html'),
    unityGame: path.resolve(__dirname, 'unity-game.html'),
    unityComparison: path.resolve(__dirname, 'unity-comparison.html'),
  }).filter(([, file]) => fs.existsSync(file)),
);

// The dev server lists public files once and can lose some when Git rewrites them (18 beach people vanished that way).
// Models are therefore always read from disk.
const modelsFromDisk = {
  name: 'models-from-disk',
  configureServer(server: ViteDevServer) {
    const root = path.resolve(__dirname, 'public/models');
    server.middlewares.use('/models', (req, res, next) => {
      let file: string;
      try { file = path.join(root, decodeURIComponent((req.url ?? '').split('?')[0])); } catch { return next(); }
      if (!file.endsWith('.glb') || !file.startsWith(root + path.sep)) return next();
      fs.stat(file, (error, stat) => {
        if (error || !stat.isFile()) { res.statusCode = 404; return res.end(); }
        res.setHeader('Content-Type', 'model/gltf-binary');
        res.setHeader('Content-Length', stat.size);
        res.setHeader('Cache-Control', 'no-cache');
        if (req.method === 'HEAD') return res.end();
        fs.createReadStream(file).on('error', () => res.destroy()).pipe(res);
      });
    });
  },
};

export default defineConfig(() => {
  return {
    plugins: [modelsFromDisk, react(), tailwindcss()],
    resolve: {
      alias: {
        '@': path.resolve(__dirname, '.'),
      },
    },
    build: {
      rollupOptions: {
        input: htmlInputs,
        output: {
          manualChunks(id) {
            if (id.includes('vite/preload-helper')) return 'vendor-react';
            if (!id.includes('node_modules')) return;
            // React on its own: otherwise it is packed with the old 3D library, and every player downloads both.
            if (/\/node_modules\/(react|react-dom|scheduler|use-sync-external-store)\//.test(id.replace(/\\/g,'/'))) return 'vendor-react';
            if (id.includes('/three/')) return 'vendor-three';
            if (id.includes('/@react-three/')) return 'vendor-r3f';
            if (id.includes('/motion/') || id.includes('/framer-motion/')) return 'vendor-motion';
            if (id.includes('/lucide-react/')) return 'vendor-icons';
          },
        },
      },
    },
    server: {
      host: '0.0.0.0',
      port: 3000,
      allowedHosts: true,
      // HMR is disabled in AI Studio via DISABLE_HMR env var.
      // Do not modifyâfile watching is disabled to prevent flickering during agent edits.
      hmr: process.env.DISABLE_HMR !== 'true',
      // Large model copies can briefly lock files on Windows; reload after changing assets.
      watch: { ignored: file => {
        const normalized=file.replace(/\\/g,'/');
        return /(?:^|\/)(?:UnityComparison|artifacts)(?:\/|$)/.test(normalized)
          || /\/public\/unity-[^/]+(?:\/|$)/.test(normalized)
          || /\/public\/models\/(?:game-fit|people-preview)(?:\/|$)/.test(normalized);
      } },
    },
  };
});

