# 썸네일 저장 디자인 (1080x1080)

사용자가 확정한 디자인입니다. 사진, 제목, 부제, 전화번호만 바꿔서 사용합니다. 저장소 맨 위 폴더에서 실행합니다.

## 샘플 1 (사용자 확정, 2026-12-23): 올바른종합환경 현장 후기
글씨가 크고 또렷한 기본형. 부제는 | 로 두 줄로 나눔.

    python3 blog-automation/thumbnail/render.py cover 사진.jpg -o 출력.jpg --brand ab --title "LG 시스템에어컨|*분해세척|현장 후기" --sub "열교환기 냉각핀과 내부 부품 속|오염물질까지 깨끗하게 세척했습니다" --foot "010-4705-7970" --pos "60%" --zoom 1.15 --up 120

## 샘플 2: 사진 강조형
샘플 1에 --scale 0.82 를 붙여 글씨를 줄이고 사진을 넓게 보여줌. 사진 위치는 --zoom 1.2 --up 70 부터 맞춰봄. 더 작게는 --scale 0.7.

현장 사진이 들어간 완성 이미지는 저장소가 공개 상태라 올리지 않음.

## 1. 올바른종합환경 기본 (samples/1_olbareun.jpg)
파랑·노랑, 잘난체. 노란 태그에 업체명, 아래에는 전화번호만 표시. 로고는 넣지 않음.

    python3 blog-automation/thumbnail/render.py cover 사진.jpg -o 출력.jpg --brand ab --title "사무실 에어컨 청소|*문의하기 전|준비할 정보" --sub "분해청소 작업 과정까지 한 번에" --foot "010-4705-7970"

## 2. 아이엠클리닝 기본 (samples/2_imcleaning.jpg)
흰·파·검, 잘난체. 1번과 같은 배치. 전화번호는 확인되면 --foot 에 넣음.

    python3 blog-automation/thumbnail/render.py cover 사진.jpg -o 출력.jpg --brand im --title "첫 줄|*강조 줄|셋째 줄" --sub "부제"

## 3. 아이엠클리닝 사진 2장 (samples/3_imcleaning_two_photos.jpg)
기존 블로그 방식, 도현체. 현장 사례 글에 적합.

    python3 blog-automation/thumbnail/render.py duo 사진1.jpg 사진2.jpg -o 출력.jpg --brand im --title "문정동 H비지니스파크 에어컨 클리닝"

## 올바른종합환경 색상 조합 (samples/olbareun_colors/)
1번 명령의 --brand 값만 바꿉니다.
- ab: 파랑 바탕 + 노랑 강조 (기본)
- ab-yellow: 노랑 바탕 + 파랑 글자
- ab-white: 흰 바탕 + 파랑 글자
- ab-white-yellow: 흰 바탕 + 파랑 글자 + 노랑 태그·밑줄
- ab-sky: 파랑 바탕 + 하늘색 강조

## 글씨 굵기
사용자가 원래 굵기를 선택했습니다(2026-12-23). 얇게 만들 때만 --thin 1.8을 붙입니다. 숫자가 클수록 얇습니다. olbareun_colors의 예시는 얇은 버전입니다.

## 사진 위치 조절
- cover: --zoom 1.2(확대), --pos "0%"(가로 위치), --up 200(위로 올리기)
- duo: --pos, --pos2 (예: "45% 50%")

## 주의
- samples의 2번, 3번 사진은 올바른종합환경 홈페이지 사진을 쓴 예시입니다. 게시할 때는 아이엠클리닝 현장 사진으로 바꿉니다.
