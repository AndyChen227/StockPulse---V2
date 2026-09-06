// Run with Node and Playwright installed; all network responses are local fixtures.
const { chromium } = require('playwright');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const root = path.resolve(__dirname, '..');
const assets = path.join(root, 'src/stockpulse/web');

(async () => {
  const browser = await chromium.launch({ headless: true, ...(process.env.PLAYWRIGHT_CHANNEL ? { channel: process.env.PLAYWRIGHT_CHANNEL } : {}) });
  try {
    for (const width of [1440, 390]) {
      const page = await browser.newPage({ viewport: { width, height: 1000 }, reducedMotion: 'reduce' });
      const errors = [], requests = [];
      page.on('pageerror', error => errors.push(error.message));
      let mode = 'populated';
      const day = new Date().toISOString().slice(0, 10);
      const metric = { stat_date: day, analyzed_count: 10, sentiment_score: .4, average_confidence: .8,
        bullish_count: 5, neutral_count: 4, bearish_count: 1, low_confidence_count: 1, sample_adequacy: { label: 'Full daily bounded sample' } };
      const anomaly = { stat_date: day, created_at: `${day}T18:01:00Z`, fingerprint: 'evaluation-test',
        status: 'anomaly', severity: 'medium', signals: ['bullish_shift'], explanation: 'Sentiment crossed the threshold.',
        history_days: 7, current_messages: 10, current_sentiment: .4, baseline_sentiment: 0,
        sentiment_shift: .4, baseline_start_date: day, baseline_end_date: day, thresholds: { sentiment_shift: .35, topic_share_shift: .25 } };
      const run = { run_id: 'run-test', action: 'pipeline', status: 'failed', started_at: `${day}T18:00:00Z`,
        finished_at: `${day}T18:01:00Z`, message_count: 5, inserted_count: 5, duplicate_count: 0,
        collection_session: 'evening', error_type: 'ExampleError', error_message: '<img src=x onerror=alert(1)>', external_run_id: 'external-test' };
      await page.route('**/*', async route => {
        const url = new URL(route.request().url());
        if (url.pathname === '/' || url.pathname.startsWith('/assets/')) {
          const file = url.pathname === '/' ? 'index.html' : path.basename(url.pathname);
          return route.fulfill({ body: fs.readFileSync(path.join(assets, file)), contentType: file.endsWith('.js') ? 'text/javascript' : file.endsWith('.css') ? 'text/css' : 'text/html' });
        }
        requests.push(url);
        if (mode === 'error') return route.fulfill({ status: 503, json: { error: { message: 'Fixture unavailable' } } });
        let data;
        switch (url.pathname) {
          case '/api/v1/ready': data = { status: 'ready' }; break;
          case '/api/v1/overview': data = { latest_metric: mode === 'empty' ? null : metric, latest_run: run,
            latest_anomaly: mode === 'empty' ? null : anomaly, freshness: { status: 'overdue', next_collection_at: `${day}T22:00:00Z` } }; break;
          case '/api/v1/metrics/sentiment': data = { data: mode === 'empty' ? [] : [metric] }; break;
          case '/api/v1/topics': data = { data: mode === 'empty' ? [] : [{ topic: 'Robotaxi', message_count: 3, average_score: 1 }] }; break;
          case '/api/v1/anomalies': data = { data: mode === 'empty' ? [] : [anomaly] }; break;
          case '/api/v1/runs': data = { data: mode === 'empty' ? [] : [run] }; break;
          case '/api/v1/runs/run-test': data = { data: run }; break;
          case '/api/v1/messages': data = { data: mode === 'empty' ? [] : [{ message_id: 1, body: 'Robotaxi <script>bad()</script>', username: 'tester', ai_sentiment: 'Bullish', ai_confidence: .8, topics: [], created_at: `${day}T18:00:00Z`, url: 'javascript:alert(1)' }], meta: { has_more: false, next_cursor: null } }; break;
          default: throw new Error(`Unexpected browser request: ${url}`);
        }
        if (url.pathname === '/api/v1/messages' && url.searchParams.get('query')) {
          data.data[0].body = url.searchParams.get('query');
          if (url.searchParams.get('query') === 'slow response') await new Promise(resolve => setTimeout(resolve, 200));
        }
        await route.fulfill({ json: data });
      });
      await page.goto('http://stockpulse.test/');
      await page.locator('.run-detail-button').waitFor();
      await page.locator('#anomaly-sources blockquote').waitFor();
      assert.match(await page.locator('#anomaly-details').innerText(), /evaluation-test/);
      assert.equal(await page.locator('#anomaly-sources script').count(), 0);
      assert.equal(await page.locator('a[href^="javascript:"]').count(), 0);
      await page.locator('#range-select').selectOption('7');
      await page.waitForFunction(() => !document.getElementById('refresh-button').disabled);
      for (const endpoint of ['topics', 'anomalies', 'runs', 'metrics/sentiment']) {
        const matching = requests.filter(url => url.pathname === `/api/v1/${endpoint}`);
        assert.ok(matching.at(-1).searchParams.has('start_date'), endpoint);
      }
      await page.locator('.run-detail-button').click();
      await page.getByText('ExampleError', { exact: true }).waitFor();
      assert.equal(await page.locator('#run-detail img').count(), 0);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth + 1), true);
      if (process.env.STOCKPULSE_SCREENSHOT_DIR) {
        fs.mkdirSync(process.env.STOCKPULSE_SCREENSHOT_DIR, { recursive: true });
        await page.screenshot({ path: path.join(process.env.STOCKPULSE_SCREENSHOT_DIR, `dashboard-${width}.png`), fullPage: true });
      }
      await page.locator('#message-query').fill('slow response');
      await page.locator('#message-filters button[type="submit"]').click();
      await page.locator('#message-query').fill('fast response');
      await page.locator('#message-filters button[type="submit"]').click();
      await page.locator('#messages-body').getByText('fast response', { exact: true }).waitFor();
      await page.waitForTimeout(300); // Let the deliberately delayed older response arrive.
      assert.match(await page.locator('#messages-body').innerText(), /fast response/);
      assert.doesNotMatch(await page.locator('#messages-body').innerText(), /slow response/);
      await page.locator('#message-query').fill('');
      mode = 'empty';
      await page.locator('#refresh-button').click();
      await page.getByText('No analyzed history yet', { exact: true }).waitFor();
      assert.equal(await page.locator('#anomaly-sources').innerText(), '');
      mode = 'error';
      await page.locator('#refresh-button').click();
      await page.locator('#global-error').waitFor({ state: 'visible' });
      assert.deepEqual(errors, []);
      assert.ok(requests.every(url => !url.pathname.includes('/actions/')));
      console.log(`Dashboard ${width}px: range, evidence, detail, escaping, empty/error states passed`);
      await page.close();
    }
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
