import { defineConfig } from 'astro/config';
import react from '@astrojs/react';
import mdx from '@astrojs/mdx';
import node from '@astrojs/node';
import remarkToc from 'remark-toc';
import rehypeSlug from 'rehype-slug';
import rehypeAutolinkHeadings from 'rehype-autolink-headings';
import tailwind from '@astrojs/tailwind';

const options = {
  remarkPlugins: [remarkToc],
  rehypePlugins: [rehypeSlug, [rehypeAutolinkHeadings, { behavior: 'append' }]],
};

const hmrConfig = createHmrConfig();

export default defineConfig({
  output: 'server',
  adapter: node({
    mode: 'standalone',
  }),
  integrations: [
    react(),
    mdx(options),
    tailwind(),
  ],
  site: 'http://localhost:9006/',
  vite: {
    server: {
      allowedHosts: ['localhost'],
      hmr: hmrConfig,
    },
    ssr: {
      external: [],
    },
  },
});

function createHmrConfig() {
  const clientPort = process.env.ASTRO_HMR_PORT ? Number(process.env.ASTRO_HMR_PORT) : undefined;
  const protocol = process.env.ASTRO_HMR_PROTOCOL;

  if (!protocol && !clientPort) {
    return undefined;
  }

  return {
    ...(protocol ? { protocol } : {}),
    ...(clientPort ? { clientPort } : {}),
  };
}
