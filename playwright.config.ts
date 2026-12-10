import { defineConfig } from '@playwright/test'
import { existsSync } from 'node:fs'
import { join } from 'node:path'

const chrome = process.platform === 'win32' && process.env.LOCALAPPDATA
  ? join(process.env.LOCALAPPDATA, 'Google', 'Chrome', 'Application', 'chrome.exe') : ''
const edge = process.platform === 'win32' && process.env['PROGRAMFILES(X86)']
  ? join(process.env['PROGRAMFILES(X86)'], 'Microsoft', 'Edge', 'Application', 'msedge.exe') : ''
const executablePath = process.env.PLAYWRIGHT_EXECUTABLE_PATH || (chrome && existsSync(chrome) ? chrome : edge && existsSync(edge) ? edge : undefined)
export default defineConfig({
  testDir: './browser-tests', timeout: 90_000, workers: 1, reporter: 'list',
  use: { headless: true, launchOptions: executablePath ? { executablePath } : {}, screenshot: 'only-on-failure', trace: 'retain-on-failure' },
})
