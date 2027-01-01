# AI 뉴스·사건 모음 (news/)

주소: https://yeonu69.github.io/AI-literacy-with-movie/news/

## 새 소식 더하는 법
1. `items.json`의 `items` 목록에 한 줄을 더합니다. 날짜순 정렬은 생성기가 합니다.
   - `date`: `2027-01-07` 또는 `2027-01`
   - `cat`: `incident`(사건·사고), `physical`(피지컬 AI·로봇), `ces`, `model`(새 모델·서비스), `policy`(정책·사회) 가운데 하나 이상
   - `chapter`: 이어지는 책의 장 (예: `12장`)
   - `links`: `kind`는 `news`, `video`, `try`, `image`, `audio`
   - `image`(선택): `{"src": "img/파일.jpg", "alt": "…", "credit": "출처·라이선스"}`. 직접 찍었거나 이용이 허락된 사진만 `news/img/`에 넣습니다. 영화 장면 사진은 넣지 않습니다.
2. 큰 사건은 `features`에 특집으로, 아직 열리지 않은 행사는 `upcoming`에 넣습니다.
3. 소식마다 `detail`({"facts": [...], "why": "...", "think": "..."})을 넣으면 카드에 「한글로 자세히 보기」가 생깁니다.
4. 새 용어는 `terms`에 넣습니다(`when`, `term`, `en`, `def`, `chapter`, `era`, `links`, 이 페이지 소식 제목 `rel`, 특집 id `feat`). 2022년 11월부터 시간 순서로 둡니다.
5. `updated` 날짜를 바꾸고 `python3 news/build.py`를 실행합니다. `index.html`을 직접 고치지 않습니다.

## 16장 연장판 필드 (2027-01-01~)
- `book16`: 「16장 한눈에」 절 목록 (parts → sec {no,title,easy,go}). 각 절 anchor = `#s16-3-6` 꼴. 소식의 `book`이 그 절을 가리키면 자동으로 「이 절과 이어지는 소식」에 붙습니다.
- `weeks`: 주간 쉬운 요약 (최신을 맨 앞에). points 안의 `(16.3.6)`은 자동 링크. `rel` = 소식 title.
- 소식마다 `easy`(쉽게 말하면 한 줄), `book`[{sec,title,note}], `words`[{t,d}] 를 꼭 넣습니다.
- 업데이트: 매주 월·수 오전 + 큰 사건이 있을 때 수시.
- 용어 연대기 앞부분(`pre: true`, 1950~2022-10)은 굵직한 것만. 각 용어에 `book`[{sec,title,note}]로 책 절을 연결합니다. 연대기는 업데이트 때마다 함께 고칩니다.
