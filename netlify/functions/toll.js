// 한국도로공사 "영업소간 통행요금 조회" OpenAPI(data.ex.co.kr) 프록시.
// 인증키는 브라우저에 노출하지 않고 Netlify 환경변수 EX_API_KEY 에 보관합니다.
// (미설정 시 포털 샘플 키 "test"를 사용 — 정식 키를 발급받아 EX_API_KEY 에 넣어두세요.)
//
//   /.netlify/functions/toll?from=서울,서울산&to=부산,동부산
//   → from/to 에 영업소 이름 후보를 쉼표로 여러 개 넣으면 앞에서부터 짝을 지어 시도하고,
//     이름이 정확히 일치하는 첫 요금을 돌려줍니다. 없으면 404.
//   응답: { from, to, amt: {"1":18600,"2":19000,"3":19700,"4":26100,"5":30700,"6":9300} }
//   차종: 1=1종(승용) 2=2종(중형) 3=3종(대형) 4=4종 5=5종 6=경차
const URL_BASE = "https://data.ex.co.kr/openapi/toll/bhoinstIntoTollList";
const cache = new Map(); // 같은 함수 인스턴스가 살아있는 동안 재사용

const json = (statusCode, body) => ({
  statusCode,
  headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "public, max-age=86400" },
  body: JSON.stringify(body),
});

async function lookup(from, to) {
  const k = from + ">" + to;
  if (cache.has(k)) return cache.get(k);
  const qs = new URLSearchParams({
    key: process.env.EX_API_KEY || "test",
    type: "json",
    dprtrTolofNm: from,
    arrvTolofNm: to,
    numOfRows: "50",
    pageNo: "1",
  });
  let result = null;
  try {
    const res = await fetch(URL_BASE + "?" + qs, { signal: AbortSignal.timeout(8000) });
    const data = await res.json();
    if (data.code === "SUCCESS" && Array.isArray(data.list)) {
      const rows = data.list
        .filter((r) => r.dprtrTolofNm === from && r.arrvTolofNm === to && Number(r.nrmlKnd1Amt) > 0)
        .sort((a, b) => Number(a.nrmlKnd1Amt) - Number(b.nrmlKnd1Amt));
      if (rows.length) {
        const r = rows[0];
        result = {};
        for (let i = 1; i <= 6; i++) result[i] = Number(r["nrmlKnd" + i + "Amt"]);
      }
    }
  } catch (e) {
    result = null;
  }
  cache.set(k, result);
  return result;
}

exports.handler = async (event) => {
  const q = event.queryStringParameters || {};
  const clean = (s) => String(s || "").split(",").map((x) => x.trim()).filter((x) => x && x.length <= 20).slice(0, 3);
  const froms = clean(q.from), tos = clean(q.to);
  if (!froms.length || !tos.length) return json(400, { error: "from, to 필요" });
  for (const f of froms) {
    for (const t of tos) {
      if (f === t) continue;
      const amt = await lookup(f, t);
      if (amt) return json(200, { from: f, to: t, amt });
    }
  }
  return { statusCode: 404, headers: { "Content-Type": "application/json" }, body: JSON.stringify({ error: "일치하는 영업소 요금 없음" }) };
};
