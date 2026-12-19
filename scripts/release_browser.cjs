// Local release checks. Synthetic fixtures only. See docs/TEST_REPORT.md.
const { chromium } = require('playwright-core')
const axe = require('axe-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const { pathToFileURL } = require('node:url')
const dir = 'tmp/m7-qa/'
const port = process.env.SDQC_QA_PORT || '8501'
assert(/^\d{1,5}$/.test(port) && Number(port) >= 1024 && Number(port) <= 65535)
const url = 'http://127.0.0.1:' + port + '/'
const expectedMilestone = 'M8'
const expectedVersion = '0.8.1'
const sizes = [1920, 1440, 1024, 768, 390, 360]
const traffic = new Map()
const external = new Set()
const errors = []
const audit = {}
const layouts = []
const count = (name) => traffic.set(name, (traffic.get(name) || 0) + 1)

// Observe attempts before interception. Never log session-specific paths.
function watch(context) {
  context.on('request', request => {
    const u = new URL(request.url())
    count(request.method() + ' ' + u.origin)
    if (!u.href.startsWith(url)) external.add(u.origin)
  })
  context.on('page', p => {
    p.on('websocket', socket => {
      const origin = new URL(socket.url()).origin
      count(origin)
      if (origin !== 'ws://127.0.0.1:' + port) external.add(origin)
    })
    p.on('pageerror', e => errors.push(e.name))
    p.on('console', m => {
      if (/M7_PRIVATE_SAMPLE|window\.changed=1/.test(m.text())) errors.push('fixture in console')
    })
  })
  return context.route('**/*', route =>
    route.request().url().startsWith(url) ? route.continue() : route.abort())
}

async function scan(page, name) {
  if (!await page.evaluate(() => !!window.axe)) await page.addScriptTag({content: axe.source})
  const result = await page.evaluate(async () => {
    const tags = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
    const r = await window.axe.run(document, {runOnly: {type: 'tag', values: tags}})
    return {
      violations: Object.fromEntries(r.violations.map(v => [v.id, v.nodes.length])),
      incomplete: r.incomplete.map(v => v.id),
      details: r.violations.map(v => [v.id, v.nodes.slice(0, 3).map(n =>
        [n.target.at(-1).slice(-65), n.any.map(a => a.data)])])
    }
  })
  if (process.env.SDQC_DETAILS) console.log(name, JSON.stringify(result.details))
  audit[name] = [result.violations, result.incomplete]
}

async function session(browser) {
  const context = await browser.newContext({
    viewport: {width: 1440, height: 1100}, colorScheme: 'light', serviceWorkers: 'block'
  })
  await watch(context)
  const page = await context.newPage()
  page.setDefaultTimeout(30000)
  const sleep = ms => page.waitForTimeout(ms)
  const role = (r, name) => page.getByRole(r, {name, exact: true}).first()
  const click = async x => { await x.click(); await sleep(600) }
  const txt = t => page.getByText(t, {exact: true}).first()
  const button = name => page.locator('button:visible').filter({hasText: name}).first()
  const top = async () => {
    await page.locator('[data-testid=stMain]').evaluate(el => el.scrollTop = 0)
    await sleep(300)
  }
  const nav = async (label, tab) => {
    const link = role('tab', tab || label)
    await click(await link.isVisible() ? link : page.getByRole('radio', {name: new RegExp(label + '$')}).first())
    await top()
  }
  const select = async (key, value) => {
    await click(role('combobox', key))
    const options = page.getByRole('option')
    if (!await options.count()) await page.keyboard.press('ArrowDown')
    await click(options.filter({hasText: value}).first())
    if (await page.getByRole('listbox').isVisible()) await page.keyboard.press('Escape')
    await sleep(400)
  }
  const shot = async name => page.screenshot({path: dir + name + '.png'})
  const check = async (...terms) => {
    const body = await page.locator('body').innerText()
    for (const t of terms) assert(body.includes(t), t)
  }
  const reports = () => nav('Reports & Export', 'Reports')
  const settings = () => nav('Column Profile & Settings', 'Settings')
  const notes = () => nav('Correction Recommendations', 'Recommendations')
  const fig = page.locator('.js-plotly-plot:visible').first()
  const input = page.locator('input[type=file]')
  const upload = async (file, columns, axis) => {
    await click(txt('Upload CSV'))
    await input.setInputFiles(file)
    await txt('Original data').waitFor()
    await sleep(550)
    await check('Original text in file order')
    if (axis === 'ObservedAt') {
      await click(txt('Read raw values and whitespace'))
      await check("'ObservationID' = 'E04'", "'AirTemp_C' = ''", "'AirTemp_C' = 'Error'")
      await click(txt('Read raw values and whitespace'))
    }
    await settings()
    for (const c of columns) await select('Measurement columns', c)
    if (axis) await select('Axis (optional)', axis)
    const t = Date.now()
    await role('button', 'Run Analysis').click()
    await fig.waitFor()
    console.log('Click to first visible figure (ms)', Date.now() - t)
    await sleep(600)
    await top()
  }
  const csv = button('Download annotated CSV')
  const html = button('Download HTML report')
  const prepare = async (onlyCSV = false) => {
    await click(button('Prepare CSV'))
    await csv.waitFor()
    if (!onlyCSV) {
      await click(button('Prepare HTML report'))
      await html.waitFor()
    }
    await top()
  }
  const download = async (control, file) => {
    const [d] = await Promise.all([page.waitForEvent('download'), control.click()])
    assert.equal(await d.failure(), null)
    assert(/_[a-f0-9]{24}\.(csv|html)$/.test(d.suggestedFilename()), 'Restart with current code')
    await d.saveAs(dir + file)
    await sleep(450)
  }
  const both = async name => {
    await download(csv, name + '.csv')
    await download(html, name + '.html')
  }
  const available = async (a, b) => {
    assert.equal(await csv.count(), a)
    assert.equal(await html.count(), b)
  }
  const t = Date.now()
  await page.goto(url)
  await txt('Choose a dataset').waitFor()
  assert.equal(await page.locator('.sdqc-brand small').innerText(), expectedMilestone)
  assert((await page.title()).startsWith('SDQC ' + expectedMilestone + ' · v' + expectedVersion + ' ·'))
  console.log('Startup (ms)', Date.now() - t)
  await sleep(600)
  return {page, click, role, select, nav, txt, button, shot, check, top, sleep, reports, settings,
    notes, fig, input, upload, csv, prepare, download, both, available, close: () => context.close()}
}

async function inspect(s, theme, view) {
  const {page, sleep, top, shot} = s
  for (const width of sizes) {
    await page.setViewportSize({width, height: 1000})
    await sleep(400)
    await top()
    const measure = await page.evaluate(() => {
      const main = document.querySelector('[data-testid=stMain]')
      const controls = Array.from(main.querySelectorAll(
        'button, [role=combobox], input[type=text], [role=tab]'))
        .filter(el => !el.closest('[data-testid=stDataFrame],.js-plotly-plot'))
        .map(el => el.getBoundingClientRect()).filter(r => r.width > 2 && r.height > 2)
      const outside = controls.filter(r => r.x < -1 || r.right > innerWidth + 1)
      return [Math.max(document.documentElement.scrollWidth - innerWidth,
        main.scrollWidth - main.clientWidth), outside.length, controls.length]
    })
    layouts.push([theme, view, width, ...measure])
    if ((width === 1440 || width === 360) && view !== 'prepared') {
      await shot(theme + '-' + view + '-' + width)
    }
    if (width === 360 && view === 'Upload') {
      const tab = s.role('tab', 'Issues')
      await tab.hover()
      await sleep(400)
      assert(await tab.evaluate(el =>
        getComputedStyle(el.querySelector('p')).color ===
        getComputedStyle(document.querySelector('.st-key-workspace')).color))
    }
    if ([1440, 360].includes(width)) await scan(page, theme + '-' + view + '-' + width)
  }
  await page.setViewportSize({width: 1440, height: 1100})
  await sleep(500)
}

async function keyboard(s) {
  const {page, sleep} = s
  const group = page.locator('.st-key-section button[aria-checked=true]')
  await group.focus()
  await page.keyboard.press('Tab')
  await page.keyboard.press('Shift+Tab')
  const info = await page.evaluate(() => {
    const e = document.activeElement
    return [e.getAttribute('role'), e.matches(':focus-visible'), getComputedStyle(e).outlineStyle]
  })
  console.log('Focus return', info)
  assert.deepEqual(info, ['radio', true, 'solid'])
  await page.keyboard.press('ArrowRight')
  await sleep(700)
  await page.keyboard.press('Space')
  await sleep(700)
  assert((await group.innerText()).includes('Quality Issues'))
  await page.keyboard.press('ArrowLeft')
  await sleep(450)
  await page.keyboard.press('Enter')
  await sleep(800)
  assert((await group.innerText()).includes('Overview'))
  console.log('Keyboard navigation verified')
}

async function reference(browser) {
  const s = await session(browser)
  try {
    await s.settings()
    await s.page.getByText(/Mixed columns outside numeric checks/).first().waitFor()
    await s.click(s.txt('Use SRS example settings'))
    await s.page.getByText(/Signal · Numeric · 0 to 100 inclusive/).first().waitFor()
    await s.click(s.role('button', 'Run Analysis'))
    await s.fig.waitFor()
    await s.page.locator('.js-plotly-plot:visible').nth(1).waitFor()
    await s.check('Valid 1', 'Missing 1', 'Invalid 1', 'Needs review 1')
    await s.top()
    await s.shot('reference-overview')
    await s.reports()
    await s.prepare()
    await s.both('reference')
    await offline(browser, ['reference'])
  } finally {
    await s.close()
  }
}

async function environment(browser) {
  const s = await session(browser)
  const {page, click, nav, settings, txt, button, check, fig, select, notes, reports, available} = s
  await s.upload('data/samples/environmental_observations.csv', ['AirTemp_C'], 'ObservedAt')
  await check('Valid 7', 'Invalid 1', 'Missing 1', 'Needs review 1')
  await keyboard(s)
  await nav('Quality Issues', 'Issues')
  await select('Issue category', 'MISSING')
  await check('1 of 3')
  await click(txt('Read full issues on this page'))
  await check('Blank cell.')
  await nav('Statistical Analysis', 'Statistics')
  await check('15.375', '13.0', '6.5', '20.5')
  await nav('Visualizations', 'Charts')
  await fig.waitFor()
  await click(txt('Approved axis'))
  const line = await fig.evaluate(el => [el.data[0].y, el.data[0].connectgaps])
  assert.deepEqual(line, [[10, 11, 12, null, 13, null, 14, 15, 16, 32], false])
  for (const label of ['Histogram', 'Box plot']) {
    await click(txt(label))
    await check('8 finite readings', 'Inspect chart data')
    await page.locator('.js-plotly-plot:visible').nth(1).waitFor()
  }
  await notes()
  await click(txt('Median'))
  await select('Estimate only these measurements', 'AirTemp_C')
  await click(button('Generate Recommendations'))
  await check('Estimated — Not an observed measurement')
  for (const theme of ['Light', 'Dark']) {
    if (theme === 'Dark') {
      await click(s.role('button', 'Main menu'))
      await click(page.locator('button,[role=menuitem],[role=radio],[role=menuitemradio]')
        .filter({hasText: theme}).last())
      await page.keyboard.press('Escape')
      await s.sleep(500)
    }
    for (const [label, tab] of [['Upload & Preview', 'Upload'], ['Column Profile & Settings', 'Settings'],
      ['Overview', 'Overview'], ['Quality Issues', 'Issues'], ['Statistical Analysis', 'Statistics'],
      ['Visualizations', 'Charts'], ['Correction Recommendations', 'Recommendations'],
      ['Reports & Export', 'Reports']]) {
      await nav(label, tab)
      await inspect(s, theme, tab)
      console.log(theme, tab)
    }
  }
  await click(txt('Report options'))
  for (const label of ['Use approved axis', 'Histogram', 'Box plot']) await click(txt(label))
  await click(txt('Report options'))
  await s.prepare()
  await check('3/3 issues', '10/10 rows', '3/3 notes', 'Excel')
  await s.both('environment')
  await inspect(s, 'Dark', 'prepared')
  for (const css of ['zoom:200%', 'font-size:200%']) {
    const style = await page.addStyleTag({content: 'html{' + css + '!important}'})
    await s.sleep(600)
    assert.equal(await page.locator('[data-testid=stMain]')
      .evaluate(el => el.scrollWidth - el.clientWidth), 0, css)
    await style.evaluate(e => e.remove())
  }
  await notes()
  await click(txt('Disabled'))
  await reports()
  await check('Previous recommendations expired')
  await available(1, 0)
  await settings()
  await select('Outlier method · column 4', 'Disabled')
  await reports()
  await available(0, 0)
  await check('Downloads cleared')
  await s.close()
}

async function physics(browser) {
  const s = await session(browser)
  await s.upload('data/samples/physics_measurements.csv', ['Extension_mm', 'Force_N'], 'Elapsed_s')
  await s.nav('Statistical Analysis', 'Statistics')
  await s.check('Mean 7.0', 'Mean 1.75')
  await s.notes()
  await s.click(s.button('Generate Recommendations'))
  await s.check('No recommendations')
  await s.reports()
  await s.prepare()
  await s.both('physics')
  await s.settings()
  await s.click(s.role('button', 'Run Analysis'))
  await s.fig.waitFor()
  await s.reports()
  await s.available(0, 0)
  await s.prepare()
  await s.nav('Upload & Preview', 'Upload')
  const edge = Buffer.from('id,tag,reading\r\n001,"a\r\nb",1\r\n002,=1+1,2\r\n003,"<script>window.changed=1</script>",\r\n004,Δ,4\r\n005,@a,5\r\n006,  text  ,6\r\n007,NA,7\r\n008,b,8\r\n009,c,100\r\n')
  fs.writeFileSync(dir + 'edge-original.csv', edge)
  await s.input.setInputFiles({name: 'edge.csv', mimeType: 'text/csv', buffer: edge})
  await s.sleep(1000)
  await s.reports()
  await s.available(0, 0)
  await s.settings()
  await s.select('Measurement columns', 'reading')
  await s.click(s.role('button', 'Run Analysis'))
  await s.fig.waitFor()
  await s.reports()
  await s.prepare()
  await s.check('possible formula triggers')
  await s.both('edge')
  assert(!await s.page.evaluate(() => window.changed))
  await s.nav('Upload & Preview', 'Upload')
  await s.input.setInputFiles({name: 'bad.csv', mimeType: 'text/csv',
    buffer: Buffer.from('a,b\n"M7_PRIVATE_SAMPLE,2')})
  await s.sleep(900)
  await s.check('Review your settings or choose another file.')
  assert(!/Traceback|M7_PRIVATE_SAMPLE|[A-Z]:\\/.test(await s.page.locator('body').innerText()))
  await s.shot('rejected')
  await scan(s.page, 'rejection')
  await s.reports()
  await s.available(0, 0)
  await s.close()
}

async function isolation(browser) {
  // Prepare same-name, equal-length files in overlapping sessions before either download.
  const clients = await Promise.all([session(browser), session(browser)])
  const rows = Array(8000).fill('2,' + 'x'.repeat(150))
  for (const [i, s] of clients.entries()) {
    const copy = rows.slice()
    copy[1234] = '2,M7_PRIVATE_SAMPLE_' + i + 'x'.repeat(131)
    const buffer = Buffer.from('v,note\n' + copy.join('\n') + '\n')
    assert(buffer.length > 1024 ** 2)
    await s.upload({name: 'synthetic.csv', mimeType: 'text/csv', buffer}, ['v'])
    await s.reports()
    await s.prepare(true)
    assert(/_[a-f0-9]{24}\.csv/.test(await s.page.locator('body').innerText()),
      'Restart the server with the current delivery code')
  }
  for (const [i, s] of clients.entries()) {
    const file = 'isolation-' + i + '.csv'
    await s.download(s.csv, file)
    const lines = fs.readFileSync(dir + file, 'utf8').trimEnd().split(/\r?\n/)
    assert.equal(lines.length, 8001)
    assert.equal(lines[0].replace(/^\uFEFF/, ''), 'v,note,quality_status,quality_reasons')
    for (const [index, row] of rows.entries()) {
      const expected = index === 1234 ? '2,M7_PRIVATE_SAMPLE_' + i + 'x'.repeat(131) : row
      assert.equal(lines[index + 1], expected + ',VALID,')
    }
    assert(!lines.some(row => row.includes('M7_PRIVATE_SAMPLE_' + (1 - i))))
    await s.close()
  }
}

async function offline(browser, names = ['environment', 'physics', 'edge']) {
  for (const name of names) {
    const context = await browser.newContext({viewport: {width: 1280, height: 980}, offline: true})
    const p = await context.newPage()
    const file = pathToFileURL(dir + name + '.html').href
    let requests = 0
    p.on('request', r => {
      requests++
      if (r.url() !== file) external.add(new URL(r.url()).origin)
    })
    p.on('pageerror', e => errors.push(e.name))
    await p.goto(file)
    const badge = await p.locator('.report-header .badge-format').innerText()
    assert.equal(badge.split(' · ')[0], 'Application ' + expectedMilestone)
    const report = await p.evaluate(() => ({
      active: document.querySelectorAll('script,iframe,embed,img,link,[onload],[src],[href]').length,
      changed: !!window.changed, charts: document.querySelectorAll('.chart-card svg').length,
      body: document.body.innerText
    }))
    assert(!report.active && !report.changed)
    assert.equal((await p.locator('.report-header .brand-text').textContent()).trim(),
      'SDQC · Scientific Data Quality Checker · v' + expectedVersion)
    if (name === 'reference') {
      for (const term of ['Application ' + expectedMilestone, 'Error', 'INVALID', '420',
        'NEEDS_REVIEW', '222.05', '24.1']) assert(report.body.includes(term), term)
    }
    if (name === 'environment') {
      for (const term of ['15.375', '13.0', '6.5', '20.5', 'Estimated — Not an observed measurement',
        'Records 1–10', '8 finite', '2 gaps', 'Source time']) assert(report.body.includes(term), term)
      assert.equal(report.charts, 5)
      await p.screenshot({path: dir + 'offline.png'})
    }
    if (name === 'physics') assert(report.body.includes('No quality issues'))
    if (name === 'edge') assert(report.body.includes('<script>window.changed=1</script>'))
    for (const width of sizes) {
      await p.setViewportSize({width, height: 960})
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0)
    }
    await p.emulateMedia({media: 'print'})
    const pdf = await p.pdf({format: 'A4', printBackground: true})
    assert.equal(pdf.toString('ascii', 0, 4), '%PDF')
    assert.equal(requests, 1)
    console.log('Offline', name, 'A4 PDF bytes', pdf.length)
    await context.close()
  }
}

async function main() {
  fs.mkdirSync(dir, {recursive: true})
  const browser = await chromium.launch({channel: 'chrome', headless: true,
    args: ['--disable-background-networking']})
  try {
    console.log('Chrome', browser.version(), 'axe', axe.version)
    for (const item of [reference, environment, physics, isolation, offline]) {
      if (process.argv.length < 3 || process.argv.includes(item.name)) await item(browser)
    }
  } finally {
    console.log('Traffic', JSON.stringify([...traffic]), 'External', [...external], 'Errors', errors)
    console.log('Layouts', layouts.length, JSON.stringify(layouts.filter(a => a[3] || a[4])))
    console.log('Scans', JSON.stringify(audit))
    await browser.close()
  }
  for (const [view, [violations]] of Object.entries(audit)) {
    assert.deepEqual(violations, {}, view)
  }
  assert(!errors.length && !external.size)
  assert(layouts.every(a => !a[3] && !a[4]))
}
main().catch(error => { console.error(error); process.exitCode = 1 })
