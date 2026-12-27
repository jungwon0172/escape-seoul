# 서울 방탈출 가이드

서울 방탈출 브랜드 9곳, 지점 38곳, 테마 133종을 비교하는 정적 사이트입니다. HTML을 직접 고치지 마세요. 다음 만들기 때 덮어씁니다.

## 고치는 곳
- `build/content/themes.txt` 테마, `branches.txt` 지점, `brands.txt` 브랜드 글
- `build/content/guides.txt` 가이드, `awards.txt` 어워즈, `news.txt` 소식, `indie.txt` 다른 매장, `courses.txt` 코스
- `build/pages.py` 소개·문의·개인정보·약관, `build/static/` 디자인과 동작
- `build/titles.json` 원래 제목. 허락 없이 바꾸지 않습니다.

## 만들기
```
python3 build/build.py     # 표준 라이브러리만 씁니다
python3 build/fonts.py <Pretendard woff2 폴더> <song-myung/files 폴더>   # 새 글자가 늘었을 때만
node build/og.js           # 새 페이지의 공유 이미지. playwright 필요
python3 build/check.py     # 깨진 링크, 태그, 제목 검사
```
정보를 다시 확인했으면 `build/build.py`의 확인한 날(DAY)을 바꾸세요. main에 푸시하면 Vercel이 배포합니다.
