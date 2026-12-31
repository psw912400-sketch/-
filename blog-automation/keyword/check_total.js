// 네이버 통합검색(휴대폰 화면)에서 두 블로그 글의 위치를 확인한다.
// 사용법: NODE_PATH=$(npm root -g) node check_total.js "광명 사무실 청소" "일직동 사무실 청소" …
// 순서는 광고·플레이스·AI 브리핑을 뺀 블로그 글끼리의 순서, 화면은 휴대폰을 몇 번째 넘겨야 보이는지.
// 자동완성은 사람들이 실제로 찾는 표현인지 가늠하는 참고용이며 검색량 수치가 아니다.
const { chromium, devices } = require('playwright');
const OUR = ['psw2322', 'pink123bird'], Q = process.argv.slice(2);
(async () => {
  const b = await chromium.launch(process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY } } : {});
  const dev = devices['iPhone 13'], c = await b.newContext({ ...dev, deviceScaleFactor: 1, locale: 'ko-KR' });
  let k = 0;
  const work = async () => {
    const p = await c.newPage();
    while (k < Q.length) {
      const q = Q[k++];
      try {
        await p.goto('https://m.search.naver.com/search.naver?where=m&query=' + encodeURIComponent(q), { timeout: 25000, waitUntil: 'domcontentloaded' });
        await p.waitForTimeout(1500);
        const r = await p.evaluate(() => {
          const root = document.querySelector('#ct'), o = [], seen = new Set();
          if (!root) return null;
          for (const a of root.querySelectorAll('a[href*="blog.naver.com/"]')) {
            const m = a.href.match(/blog\.naver\.com\/([\w-]+)\/(\d{9,})/), box = a.getBoundingClientRect();
            if (!m || box.height < 5 || seen.has(m[2])) continue;
            let s = a; while (s.parentElement !== root) s = s.parentElement;
            if (!/fsolid/.test(s.className)) continue;
            seen.add(m[2]); o.push([m[1], m[2], box.top + scrollY]);
          }
          const pl = document.querySelector('#place-app-root');
          return { o: o.sort((x, y) => x[2] - y[2]), pl: pl ? pl.getBoundingClientRect().top + scrollY : null };
        });
        if (!r) { console.log(q, '| 조회 실패(잠시 뒤 다시)'); continue; }
        const H = dev.viewport.height, scr = y => Math.floor(y / H) + 1;
        const ours = r.o.map((x, i) => [i + 1, ...x]).filter(x => OUR.includes(x[1])).map(x => `${x[0]}번째(${x[1]}/${x[2]}, ${scr(x[3])}화면)`);
        const ac = await c.request.get('https://ac.search.naver.com/nx/ac?st=100&r_format=json&r_enc=UTF-8&q_enc=UTF-8&q=' + encodeURIComponent(q)).then(x => x.json()).then(j => j.items.flat().map(x => x[0]).slice(0, 5)).catch(() => ['조회 실패']);
        console.log(q, '|', ours.join(', ') || '없음', '| 블로그 글', r.o.length, '| 첫 글', r.o[0] ? scr(r.o[0][2]) + '화면' : '-', '| 플레이스', r.pl === null ? '없음' : scr(r.pl) + '화면', '| 자동완성', ac.join(', ') || '없음');
      } catch (e) { console.log(q, '| 조회 실패:', e.message.split('\n')[0]); }
    }
  };
  await Promise.all([work(), work(), work()]); await b.close();
})();
