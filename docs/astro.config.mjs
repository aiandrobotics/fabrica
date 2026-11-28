import { createAirStarlightConfig } from '@air-robotics/docs-theme';
import starlight from '@astrojs/starlight';
import { defineConfig } from 'astro/config';

export default defineConfig({
  output: 'static',
  integrations: [
    starlight({
      ...createAirStarlightConfig({
        title: 'Fabrica Docs',
        description: 'Documentation for Fabrica — Air Robotics open-source cloth folding robot.',
        githubUrl: 'https://github.com/aiandrobotics/fabrica',
        customCss: ['./src/styles/custom.css'],
        sidebar: [
          { label: 'Start Here', items: [{ slug: 'index' }] },
          { label: '1 · Plan', items: [{ autogenerate: { directory: 'plan' } }] },
          { label: '2 · 3D Print', items: [{ autogenerate: { directory: 'print' } }] },
          { label: '3 · Build Electronics', items: [{ autogenerate: { directory: 'electronics' } }] },
          { label: '4 · Firmware', items: [{ autogenerate: { directory: 'firmware' } }] },
          { label: '5 · Assemble', items: [{ autogenerate: { directory: 'assemble' } }] },
          { label: '6 · Mobile App', items: [{ autogenerate: { directory: 'app' } }] },
          { label: '7 · Calibrate & Fold', items: [{ autogenerate: { directory: 'use' } }] },
          { label: 'Reference', items: [{ autogenerate: { directory: 'reference' } }] },
        ],
      }),
      components: {
        Header: './src/components/CollapsibleHeader.astro',
      },
    }),
  ],
});
