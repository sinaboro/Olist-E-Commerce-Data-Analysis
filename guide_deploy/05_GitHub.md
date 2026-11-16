# 7장. GitHub 에 올리기

> [!GOAL] 학습 목표
> - git 의 작업 흐름(add → commit → push)을 설명할 수 있다.
> - GitHub 에 저장소를 만들고 `olist_dashboard` 폴더를 올린다.

## 7.1 git 과 GitHub

@@image docs/images/deploy/p30_1.png | 그림 7-1  git 의 작업 흐름 — 고칠 때마다 add → commit → push 3단계 반복

| 용어 | 뜻 |
|---|---|
| git | 내 컴퓨터에서 파일의 변경 이력을 기록하는 프로그램 |
| 저장소 (repository) | git 이 관리하는 프로젝트 폴더 (안에 숨김 폴더 `.git` 이 생김) |
| commit | 현재 상태를 메시지와 함께 기록 ('저장하기') |
| GitHub | 저장소를 인터넷에 올려 두는 서비스 ('클라우드 저장') |
| remote · origin | 내 저장소와 연결된 GitHub 저장소 주소 (기본 이름이 origin) |
| push | 내 commit 들을 GitHub 로 올리기 |
| branch (main) | 작업 줄기. 기본 줄기의 이름을 `main` 으로 맞춘다 |

## 7.2 (처음 한 번) GitHub 가입과 git 설정

1. `https://github.com` 에서 **Sign up** 으로 가입합니다(구글 계정으로도 가능). 아이디(예: `sinaboro`)가 저장소 주소에 들어갑니다.
2. VS Code 터미널에서 git 이 설치되어 있는지 확인합니다. `git version 2.xx` 가 나오면 됩니다. (없다는 오류가 나면 2.1 처럼 git 을 설치하고 VS Code 를 다시 켭니다)
3. commit 에 기록될 이름과 이메일을 등록합니다. 이메일은 GitHub 가입 이메일을 쓰세요. 명령을 쳐도 아무 글자도 나오지 않으면 성공입니다.

```text
# [목적] git 이 설치됐는지 확인하고, commit 에 기록될 내 이름 · 이메일을 등록한다 (처음 한 번만).
git --version
git config --global user.name "내 이름"
git config --global user.email "github가입이메일@example.com"
```

## 7.3 GitHub 에 빈 저장소 만들기

1. GitHub 오른쪽 위 **+** → **New repository** 를 누릅니다.
2. **Repository name** 에 `olist-dashboard` 라고 씁니다. (다른 이름도 되지만 영문 · 숫자 · 하이픈만 쓰고, 이 교안은 이 이름으로 설명합니다)
3. **Choose visibility** 는 **Public** (Streamlit 무료 배포는 공개 저장소가 가장 간단합니다).
4. **Add README** 는 **Off** 그대로 둡니다. 켜면 첫 push 가 거절될 수 있습니다(9장). `.gitignore` · license 도 고르지 않습니다(No .gitignore, No license).
5. 초록 **Create repository** 를 누르고, 다음 화면의 주소 `https://github.com/내아이디/olist-dashboard.git` 을 복사해 둡니다.

@@image docs/images/deploy/p31_1.jpeg 150 | 그림 7-2  GitHub 새 저장소 만들기 화면 — 이름 입력, Public, README Off

## 7.4 내 컴퓨터에서 commit 하고 push 하기

내 GitHub 에 새로 만드는 저장소이므로 반드시 **`notebooks/olist_dashboard` 폴더 안에서** 실행합니다.

> [!WARN] 어느 폴더에서 치는지가 가장 중요하다
> 받아 둔 예시 저장소의 최상위 폴더에서 `git init` 을 하면 원본 데이터 · 노트북까지 전부 올라가고, git 으로 받았다면 이미 예시 GitHub 와 연결되어 있어 꼬입니다.
> 명령을 치기 전에 프롬프트가 **`...\notebooks\olist_dashboard>`** 로 끝나는지 꼭 확인하세요.

**① 대시보드 폴더로 이동합니다.** (6.5 에서 대시보드를 켜 둔 터미널이라면 먼저 Ctrl + C 로 끄거나, 터미널을 하나 더 엽니다)

```text
# [목적] GitHub 에 올릴 폴더(olist_dashboard) 안으로 이동한다.
# [이유] 다른 폴더에서 git 을 시작하면 원본 데이터 같은 엉뚱한 파일까지 올라간다.
cd notebooks\olist_dashboard
```

이미 `olist_dashboard` 폴더 안이면 이 명령은 건너뜁니다. (`cd ..` 은 한 단계 위로, `pwd` 는 지금 위치 확인)

**② 저장소를 만들고 올릴 파일을 확인합니다.**

```text
# [목적] 이 폴더를 git 저장소로 만들고, 올릴 파일을 목록에 담은 뒤 무엇이 담겼는지 확인한다.
git init                                   # 이 폴더를 git 저장소로 (처음 한 번)
git add .                                  # 모든 파일을 올릴 목록에 (.gitignore 에 적힌 것은 제외)
git status                                 # 무엇이 올라갈지 확인
```

`git status` 결과가 아래와 같으면 맞습니다. 파일 **7개**가 보여야 합니다.

```text
On branch master

No commits yet

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
	new file:   .gitignore
	new file:   .streamlit/config.toml
	new file:   README.md
	new file:   app.py
	new file:   data/items.csv.gz
	new file:   data/orders.csv.gz
	new file:   requirements.txt
```

- 첫 줄이 `On branch master` 여도 괜찮습니다. 아래 ④ 에서 이름을 `main` 으로 바꿉니다. (git 설치 때 기본 브랜치를 main 으로 정했다면 `main` 으로 나옵니다)
- `warning: in the working copy of '...', LF will be replaced by CRLF` 는 Windows 줄바꿈 알림일 뿐 오류가 아닙니다.
- `.ipynb` 노트북이나 `olist_…csv.gz` 원본 파일이 보이면 **엉뚱한 폴더**에서 `git init` 한 것입니다. 9장의 '잘못된 폴더에서 git init' 을 보고 되돌리세요.

**③ commit 합니다.**

```text
# [목적] 지금 상태를 '첫 버전'이라는 메시지와 함께 내 컴퓨터에 기록(저장)한다.
git commit -m "Olist 대시보드 첫 버전"
```

```text
[master (root-commit) 43b89b4] Olist 대시보드 첫 버전
 7 files changed, 219 insertions(+)
 create mode 100644 .gitignore
 ...
```

**④ 브랜치 이름을 main 으로 바꾸고, GitHub 와 연결해 올립니다.** 주소의 `내아이디` 는 내 것으로 바꿉니다.

```text
# [목적] 내 컴퓨터의 저장소를 GitHub 저장소와 연결하고 commit 을 올린다.
# [이유] Streamlit Cloud 는 GitHub 에 있는 코드를 가져가서 배포하기 때문.
git branch -M main                         # 브랜치 이름을 main 으로
git remote add origin https://github.com/내아이디/olist-dashboard.git
git push -u origin main
```

- 처음 push 하면 GitHub 로그인 창(Git Credential Manager)이 뜹니다. **Sign in with your browser** 를 눌러 브라우저에서 로그인 · 허용(Authorize)하면 됩니다. 한 번 로그인하면 컴퓨터가 기억합니다.
- 마지막에 `branch 'main' set up to track 'origin/main'.` 이 나오면 성공입니다.
- 브라우저에서 GitHub 저장소 페이지를 **새로 고쳐** 파일 목록과 README 가 보이면 끝입니다.

@@image docs/images/deploy/p32_1.jpeg 150 | 그림 7-3  push 가 끝난 저장소 — 파일 목록 아래에 README.md 내용이 표시된다 (사진은 예시 저장소)

> [!WARN] 올리면 안 되는 것
> `.gitignore` 가 가상환경(`venv/`), 임시 파일(`__pycache__/`), 비밀 정보(`.streamlit/secrets.toml`)를 막아 줍니다. `git status` 결과에 이런 파일이 보이면 commit 하지 마세요. 한 번 올라간 비밀번호 · API 키는 지워도 기록에 남습니다.

> [!NOTE] 노트북도 함께 올리고 싶다면
> 예시 저장소처럼 저장소 최상위에 app.py · data 를 두고 notebooks 폴더에 분석 노트북 3개를 함께 올릴 수도 있습니다. 원본 데이터가 크다면 `.csv.gz` 로 압축해 data 폴더에 두고, 압축을 푼 `.csv` 는 `.gitignore` 의 `data/*.csv` 규칙으로 제외하면 저장소를 가볍게 유지할 수 있습니다.

> [!LAB] 확인 문제 7 (정답은 부록 A)
> 1. 고칠 때마다 반복하는 git 명령 3단계는?
> 2. 새 저장소를 만들 때 Add README 를 켜면 어떤 문제가 생길 수 있나요?
> 3. `git init` 을 `olist_dashboard` 폴더 안에서 해야 하는 이유는?
