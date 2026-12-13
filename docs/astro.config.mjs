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
          {
            label: 'Start Here',
            collapsed: true,
            items: [
              { slug: 'index' },
              { slug: 'folding-demos' },
            ],
          },
          { label: '1 · Plan', collapsed: true, items: [{ autogenerate: { directory: 'plan' } }] },
          { label: '2 · 3D Print', collapsed: true, items: [{ autogenerate: { directory: 'print' } }] },
          { label: '3 · Firmware', collapsed: true, items: [{ autogenerate: { directory: 'firmware' } }] },
          { label: '4 · Build Electronics', collapsed: true, items: [{ autogenerate: { directory: 'electronics' } }] },
          { label: '5 · Assemble', collapsed: true, items: [{ autogenerate: { directory: 'assemble' } }] },
          { label: '6 · AIR Robotics Mobile App', collapsed: true, items: [{ autogenerate: { directory: 'app' } }] },
          { label: '7 · Calibrate & Fold', collapsed: true, items: [{ autogenerate: { directory: 'use' } }] },
          {
            label: 'Help & Support',
            collapsed: true,
            items: [
              { slug: 'reference/store-and-support' },
              { slug: 'reference/faq' },
              { label: 'Email to book a 1-Hour Video Call ($55)', link: 'mailto:contact@air-robotics.ai' },
              { slug: 'reference/troubleshooting' },
              {
                label: 'Fabrica on GitHub',
                link: 'https://github.com/aiandrobotics/fabrica',
                attrs: { target: '_blank', rel: 'noopener noreferrer' },
              },
            ],
          },
          {
            label: 'Reference',
            collapsed: true,
            items: [
              { slug: 'reference/cad-and-parameters' },
              { slug: 'reference/expansion' },
              { slug: 'reference/pinout' },
              { slug: 'reference/contribute-and-license' },
            ],
          },
          { label: 'Core Developers', collapsed: true, items: [{ autogenerate: { directory: 'developers' } }] },
        ],
      }),
      components: {
        Header: './src/components/CollapsibleHeader.astro',
        MobileMenuToggle: './src/components/MobileMenuToggle.astro',
        Sidebar: './src/components/Sidebar.astro',
      },
      tableOfContents: false,
    }),
  ],
});
