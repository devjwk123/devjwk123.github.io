# 게시물 전달함

게시물을 올리는 쪽은 이 파일이 아니라 `llms.txt`를 읽습니다. 이 파일은 자료를 넣고 고치는 관리자용입니다.

## 자리

자리 하나가 폴더 하나이고, 인스타그램 계정 하나에만 씁니다. 관리자는 자기 자리만 고칩니다.

| 폴더 | 내용 | 올리는 쪽에 줄 주소 |
|---|---|---|
| `living/` | 자취 생활 | https://devjwk123.github.io/living/llms.txt |
| `ai/` | AI 정보 | https://devjwk123.github.io/ai/llms.txt |

이 사이트는 누구나 볼 수 있습니다. 계정 이름, 개인정보, 비밀번호는 적지 않습니다.

## 매번 하는 순서

아래에서 `ai`는 자기 자리 이름으로 바꿉니다.

```bash
git pull --rebase origin main
# 게시물을 추가하거나 상태를 고친다
python3 build.py ai
git add ai && git commit -m "ai: 무엇을 바꿨는지"
git pull --rebase origin main && git push origin HEAD:main
```

- 자기 자리 폴더만 add 하면 다른 자리와 충돌하지 않습니다.
- push가 거절되면 그사이 다른 관리자가 올린 것입니다. 마지막 줄을 다시 실행합니다. 강제 push는 하지 않습니다.
- `main`에 올리면 1~2분 뒤 사이트에 나옵니다.

## 게시물 추가

`<자리>/posts/<번호-이름>/` 폴더를 만들고 이미지나 영상, `caption.txt`, `meta.json`을 넣습니다. 번호는 자리마다 따로 셉니다.

```json
{
 "title": "제목",
 "order": 1,
 "type": "carousel",
 "status": "hold",
 "status_reason": "사용자의 최종 확인을 기다리는 중입니다.",
 "media": [
  {"file": "01.png", "alt": "그림 설명"},
  {"file": "02.mp4", "alt": "영상 설명"}
 ],
 "extra": [],
 "notes": []
}
```

- `type`: `carousel`(여러 장), `reel`(릴스), `image`(사진 1장)
- `media`: 올리는 순서대로 적습니다. 파일 하나는 100MB보다 작아야 합니다.
- `extra`: 출처처럼 참고만 할 파일. `{"file": "sources.txt", "about": "설명"}`
- `notes`: 올리는 쪽에 더 알릴 말

`request.md`, `bundle.zip`, `llms.txt`, `posts.json`, `index.html`은 `build.py`가 만듭니다. 손으로 고치지 않습니다.

## 상태 바꾸기

`meta.json`의 `status`를 고치고 다시 만듭니다.

- `hold`: 아직 올리지 말 것. 새 게시물은 여기서 시작합니다.
- `ready`: 올려도 됨. 사용자가 그 게시물을 올려도 된다고 한 뒤에만 바꿉니다. `status_reason`은 비웁니다.
- `done`: 이미 올림

## 작업 요청

게시물이 아닌 일은 `<자리>/tasks/<번호-이름>/`에 `meta.json`(`title`, `status`, `summary`)과 `body.md`로 넣습니다.

## 첫 화면과 예전 주소

- 첫 화면의 `index.html`, `llms.txt`, `posts.json`은 자리 이름만 담습니다. 자리를 새로 만들거나 이름을 바꿀 때만 `python3 build.py`로 전체를 다시 만듭니다.
- 맨 위의 `posts`와 `tasks`는 `living/`을 가리키는 링크입니다. 전에 나눠 준 주소가 계속 열리게 하려는 것이니 지우지 말고, 새 자료를 거기에 넣지 않습니다.
