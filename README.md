# contest-board — 🏆 공모전·이벤트 현황판

공모전·경품 이벤트를 마감(D-DAY)·발표일·기대값(EV)으로 정리한 정적 웹 페이지입니다.

- 사이트: https://active08.github.io/contest-board/
- `index.html` — 화면(라이트/다크, 요약 카드 5개, 탭 6개, 필터, 정렬, 검색)
- `data.json` — 표시할 이벤트 목록. 페이지가 열릴 때 이 파일을 읽습니다.
- `sync_data.py` — 현황판 백엔드(`api/load`) 응답을 `data.json`으로 바꿔 주는 도우미

## 갱신 방법

`data.json`만 바꿔 커밋·푸시하면 GitHub Pages가 자동으로 다시 배포합니다(1분 안팎).

```bash
cd work/contest-board-pages
git pull --rebase --autostash -q

mini-app call <미니앱 id> GET api/load > /tmp/load.json
python3 sync_data.py /tmp/load.json data.json

git add data.json
git commit -m "data: $(TZ=Asia/Seoul date +%Y-%m-%d) 08:15 갱신"
git push origin main
```

`sync_data.py`는 세 가지 입력을 모두 받습니다: `api/load` 본문 그대로, CLI 래퍼 전체,
큰 응답을 파일로 빼 둔 경우(`data.saved_to` 경로를 스스로 찾아 읽습니다).
결과가 파일로 저장되었다는 안내가 나오면 그 경로를 그대로 넘겨도 됩니다.

- `data.json`은 `as_of`(기준 시각), `events`(이벤트 배열)만 담습니다.
  이벤트 필드는 `id, title, org, cat, field, deadline, announce, announce_note, prize,
  prize_total, winners, condition, url, effort, match, ev, ev_parts, checked, checked_at, won` 입니다.
- `checked_at`은 응모를 마쳤다고 체크한 날짜(`YYYY-MM-DD`, KST)입니다. 카드에 `12-13 응모 완료`로 표시됩니다.
- `checked`/`won`은 현황판의 기록용 값이라 그대로 옮겨 둡니다. 다만 이 웹 페이지에서
  누른 체크는 브라우저(localStorage)에만 저장되고 서버 기록과는 별개입니다.
- 이 저장소는 공개입니다. 이름·연락처·이메일 같은 개인정보나 내부 경로를 넣지 마세요.

## EV 계산

```
EV = 100 × (0.40·금액 + 0.28·당첨확률 + 0.22·관심매칭 + 0.10·시간효율)
```

금액은 상금·경품 총액(6,000만원 만점), 당첨확률은 당첨 인원(500명 만점),
관심매칭은 금융·AI·데이터·부산 관련도, 시간효율은 참여 소요 시간(5시간에서 0점)입니다.
