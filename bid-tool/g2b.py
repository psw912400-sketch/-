"""나라장터 입찰공고정보서비스(공공데이터포털) 호출."""
import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta

# 공공데이터포털 안내와 공개 예제의 주소가 서로 달라, 순서대로 시도한다.
BASE_URLS = [
    "https://apis.data.go.kr/1230000/ad/BidPublicInfoService",
    "https://apis.data.go.kr/1230000/ad/BidPublicInfoService02",
]
SEARCH_OP = "getBidPblancListInfoServcPPSSrch"
BASIS_OP = "getBidPblancListInfoServcBsisAmount"


class ApiError(Exception):
    pass


def _get(url, timeout=30):
    with urllib.request.urlopen(url, timeout=timeout) as res:
        return res.read().decode("utf-8", "replace")


def parse(text):
    """응답 본문에서 (항목 목록, 전체 건수)를 꺼낸다."""
    try:
        data = json.loads(text)["response"]
        header, body = data["header"], data.get("body") or {}
    except (ValueError, KeyError, TypeError):
        # 인증키 오류 등은 XML로 내려온다.
        raise ApiError("API 응답 오류: " + " ".join(text.split())[:200])
    if header.get("resultCode") != "00":
        raise ApiError(f"API 오류 {header.get('resultCode')}: {header.get('resultMsg')}")
    items = body.get("items") or []
    if isinstance(items, dict):
        items = items.get("item") or []
    if isinstance(items, dict):
        items = [items]
    return items, int(body.get("totalCount") or 0)


def call(key, op, params, bases=None, fetch=_get):
    # 포털에서 '인코딩' 키를 복사해도 동작하도록 한 번 풀어 준다.
    query = urllib.parse.urlencode(
        {"serviceKey": urllib.parse.unquote(key), "type": "json", **params})
    error = None
    for base in bases or BASE_URLS:
        try:
            return parse(fetch(f"{base}/{op}?{query}"))
        except urllib.error.HTTPError as e:
            error = ApiError(f"HTTP {e.code} (인증키 승인 여부를 확인하세요)")
        except urllib.error.URLError as e:
            error = ApiError(f"접속 실패: {e.reason}")
        except TimeoutError:
            error = ApiError("응답 시간 초과")
        except ApiError as e:
            error = e
    raise error


def windows(start, end, days=7):
    """조회기간 제한에 맞춰 7일 단위로 나눈다."""
    while start < end:
        nxt = min(start + timedelta(days=days), end)
        yield start, nxt
        start = nxt


def search(key, keywords, region="", days=7, now=None, **kw):
    now = now or datetime.now()
    found = {}
    for begin, end in windows(now - timedelta(days=days), now):
        for word in keywords:
            page = 1
            while True:
                params = {
                    "inqryDiv": 1,
                    "inqryBgnDt": begin.strftime("%Y%m%d%H%M"),
                    "inqryEndDt": end.strftime("%Y%m%d%H%M"),
                    "bidNtceNm": word,
                    "pageNo": page,
                    "numOfRows": 100,
                }
                if region:
                    params["prtcptLmtRgnNm"] = region
                items, total = call(key, SEARCH_OP, params, **kw)
                for it in items:
                    found[(it.get("bidNtceNo"), it.get("bidNtceOrd"))] = it
                if not items or page * 100 >= total:
                    break
                page += 1
    # 정정공고는 가장 높은 차수만 남긴다.
    latest = {}
    for (no, order), it in sorted(found.items(), key=lambda x: (str(x[0][0]), str(x[0][1]))):
        latest[no] = it
    return sorted(latest.values(), key=lambda i: i.get("bidClseDt") or "9999")


def basis_amount(key, bid_no, **kw):
    """기초금액 정보. 공개 전이면 None."""
    now = datetime.now()
    params = {"inqryDiv": 2, "bidNtceNo": bid_no, "pageNo": 1, "numOfRows": 10,
              "inqryBgnDt": (now - timedelta(days=7)).strftime("%Y%m%d%H%M"),
              "inqryEndDt": now.strftime("%Y%m%d%H%M")}
    items, _ = call(key, BASIS_OP, params, **kw)
    return items[-1] if items else None
