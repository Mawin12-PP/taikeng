import path from 'node:path'
import { fileURLToPath } from 'node:url'

const root = path.dirname(fileURLToPath(import.meta.url))

export default {
  reactStrictMode: true,
  images: { unoptimized: true },
  // the claim route reads puzzles from public/ with fs; serverless bundles do not include public/ otherwise
  outputFileTracingIncludes: { '/api/sudoku/claim': ['./public/data/sudoku/**'] },
  webpack(config) {
    config.resolve.alias = { ...config.resolve.alias, '@': path.join(root, 'src') }
    return config
  },
}
