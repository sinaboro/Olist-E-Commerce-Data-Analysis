# 8장. Streamlit Cloud 로 배포하기

> [!GOAL] 학습 목표
> - Streamlit Community Cloud 에 가입하고 GitHub 를 연결한다.
> - 저장소 · 브랜치 · 실행 파일 · 주소 · Python 버전을 설정해 배포한다.
> - 배포된 앱을 관리(재시작 · 로그 확인 · 업데이트)한다.

> [!NOTE] 이 장의 화면 사진에 대해
> 사진은 예시 저장소 `sinaboro/Olist-E-Commerce-Data-Analysis` 를 배포할 때 찍은 것입니다. 여러분은 7장에서 만든 **`내아이디/olist-dashboard`** 를 고르면 됩니다.
> 서비스 화면은 가끔 바뀝니다. 단추 이름이 조금 달라도 같은 자리의 같은 뜻의 단추를 누르면 됩니다.

## 8.1 접속하고 로그인하기

`https://share.streamlit.io` 에 접속해 **Continue to sign-in** 을 누릅니다. **GitHub 계정으로 로그인(Continue with GitHub)** 하는 것이 가장 간단합니다.
구글 계정으로 로그인해도 되지만, 이 경우 8.3 절에서 GitHub 를 따로 연결합니다.

@@image docs/images/deploy/p34_1.jpeg 140 | 그림 8-1  Streamlit Community Cloud 첫 화면

## 8.2 (처음 한 번) 계정 정보 입력

처음 로그인하면 **Set up your account** 화면이 나옵니다. 이름 · 이메일은 자동으로 채워져 있고, 아래 세 칸만 고른 뒤 **Continue** 를 누릅니다. 이 화면에서 이용 약관에 동의하게 되므로 본인이 직접 입력합니다.

| 입력 칸 | 고를 값 (예시) |
|---|---|
| What's your functional area? (하는 일) | Education 또는 Data Science 등 |
| What stage of app development are you at? (개발 단계) | 아무거나 (예: Just exploring) |
| Country or region (국가) | South Korea |

## 8.3 GitHub 연결하기

1. 로그인 후 화면 오른쪽 위 **Create app** 을 누릅니다.
2. GitHub 가 연결되지 않았다면 `You must be connected to GitHub to deploy an app` 경고가 뜹니다. **Connect to GitHub** 를 누릅니다.
3. GitHub 로그인 화면이 나오면 로그인합니다(구글로 GitHub 에 가입했다면 **Continue with Google**).
4. **Authorize streamlit**(Streamlit 에 권한 허용) 화면에서 초록 단추를 눌러 허용합니다. Streamlit 이 내 저장소를 읽어 앱을 실행할 수 있게 해 주는 권한입니다.
5. Streamlit 화면으로 돌아오면 왼쪽 위 작업 공간(Workspace) 이름이 내 GitHub 아이디로 바뀝니다.

(GitHub 로 로그인했다면 1 · 2 단계의 경고 없이 바로 8.4 로 넘어갈 수 있습니다)

@@image docs/images/deploy/p35_1.jpeg 130 | 그림 8-2  첫 앱 만들기 — 오른쪽 위 Create app

@@image docs/images/deploy/p36_1.jpeg 130 | 그림 8-3  GitHub 연결이 필요하다는 경고 → Connect to GitHub

@@image docs/images/deploy/p36_2.jpeg 130 | 그림 8-4  GitHub 로그인 화면 (구글로 가입했다면 Continue with Google)

## 8.4 앱 만들기 — 저장소 · 브랜치 · 파일 · 주소

**Create app** 을 다시 누르면 **What would you like to do?** 화면이 나옵니다. 첫 번째 **Deploy a public app from GitHub** 의 **Deploy now** 를 누릅니다.

@@image docs/images/deploy/p37_1.jpeg 130 | 그림 8-5  배포 방식 고르기 — Deploy a public app from GitHub

| 입력 칸 | 넣을 값 | 설명 |
|---|---|---|
| Repository | `내아이디/olist-dashboard` | 입력하면 아래에 내 저장소가 목록으로 뜨므로 클릭해서 고름 (오른쪽 **Paste GitHub URL** 로 저장소 주소를 붙여 넣어도 됨) |
| Branch | `main` | 저장소를 고르면 자동으로 채워짐 |
| Main file path | `app.py` | 기본값 `streamlit_app.py` 를 지우고 `app.py` 로 (7장에서 올린 저장소의 최상위에 app.py 가 있으므로) |
| App URL (optional) | 원하는 이름 (예: `olist-dashboard-kim123`) | 아래에 초록색 **Domain is available** 이 나오면 사용 가능. 이 이름이 서비스 주소가 됨 |

@@image docs/images/deploy/p38_1.jpeg 130 | 그림 8-6  저장소 이름을 입력하면 내 저장소가 목록에 뜬다

@@image docs/images/deploy/p38_2.jpeg 130 | 그림 8-7  입력을 마친 화면 — Domain is available 확인

> [!WARN] Repository 목록에 내 저장소가 없다면
> 7장의 push 가 끝났는지 GitHub 저장소 페이지에서 먼저 확인하세요. 저장소를 **Private** 로 만들었다면 목록에 안 보이거나 배포가 막힐 수 있습니다. 저장소 **Settings → General → Danger Zone → Change visibility** 에서 Public 으로 바꿀 수 있습니다.

## 8.5 Python 버전 맞추기 (Advanced settings)

**Advanced settings** 를 눌러 **Python version** 을 **3.12** 로 고르고 **Save** 를 누릅니다. (내 컴퓨터가 3.13 이어도 이 교안의 코드는 3.12 에서 확인했으므로 3.12 를 권장합니다)
기본값은 가장 최신 버전이라, 일부 패키지가 아직 지원하지 않으면 설치 오류가 날 수 있습니다.
아래 **Secrets** 칸은 API 키 같은 비밀 정보를 넣는 곳으로, 이 대시보드에는 필요 없습니다.

@@image docs/images/deploy/p39_1.jpeg 130 | 그림 8-8  Advanced settings — Python 버전 선택

## 8.6 Deploy — 서비스 시작

**Deploy** 를 누르면 서버가 `requirements.txt` 의 패키지를 설치하고 `app.py` 를 실행합니다. 1 ~ 3분 동안 'Your app is in the oven' 같은 화면이 나오다가 대시보드가 나타납니다.
주소창의 `https://내가정한이름.streamlit.app` 이 바로 서비스 주소입니다. 친구의 휴대폰에서도 열리는지 확인해 보세요.

@@image docs/images/deploy/p39_2.jpeg 140 | 그림 8-9  배포 완료 — 인터넷 주소로 누구나 접속할 수 있다

## 8.7 앱 관리하기

@@image docs/images/deploy/p40_1.jpeg 140 | 그림 8-10  My apps — 내가 배포한 앱 목록

@@image docs/images/deploy/p40_2.jpeg 140 | 그림 8-11  앱 오른쪽 ⋮ 메뉴 — Reboot(재시작) · Delete(삭제) · Analytics(방문 통계) · Settings(설정)

- **Manage app** — 대시보드 화면 오른쪽 아래 단추. 누르면 서버 로그(패키지 설치 과정, 오류 메시지)가 보입니다. **오류가 나면 가장 먼저 여기를 봅니다.**
- **Reboot** — 앱이 멈췄거나 데이터 파일을 바꿨는데 반영이 안 될 때 재시작합니다.
- **Settings** — Python 버전, Secrets, 공개 범위 등을 나중에 바꿀 수 있습니다.
- **잠자기** — 무료 배포는 한동안 접속이 없으면 앱이 잠듭니다. 접속하면 **Yes, get this app back up!** 단추가 나오고, 누르면 1분 안에 다시 켜집니다.

@@image docs/images/deploy/p41_1.jpeg 140 | 그림 8-12  Manage app 의 로그 — push 하자 'Pulling code changes from Github … Updated app!' 으로 자동 갱신

## 8.8 README 에 주소 적기

VS Code 에서 `olist_dashboard/README.md` 를 열고 `- **배포 주소**: (배포 후 여기에 …)` 줄을 내 주소로 바꿔 저장한 뒤, 8.9 의 방법으로 commit · push 하세요. 저장소를 방문한 사람이 바로 서비스로 들어갈 수 있습니다.

## 8.9 고치고 다시 배포하기 — push 만 하면 끝

배포된 앱은 GitHub 의 main 브랜치를 지켜보고 있다가 새 commit 이 push 되면 **자동으로 다시 배포**합니다(그림 8-12). Deploy 를 다시 누를 필요가 없습니다.
터미널이 `olist_dashboard` 폴더에 있는지 확인하고 실행합니다.

```text
# [목적] 고친 파일을 기록하고 GitHub 에 올린다 → Streamlit Cloud 가 알아서 다시 배포한다.
git add app.py README.md                   # 고친 파일 (모두 올리려면 git add .)
git commit -m "대시보드 제목 수정"
git push
```

1분쯤 뒤 배포 주소를 새로 고치면 바뀐 화면이 보입니다.

> [!POINT] 핵심
> 배포 = 저장소 · 브랜치(main) · 실행 파일(app.py) · 주소 · Python 버전 5가지 설정. 이후 수정은 commit + push 만 하면 자동 재배포.

> [!LAB] 확인 문제 8 (정답은 부록 A)
> 1. 배포 설정의 Main file path 에 넣는 값과 그 이유는?
> 2. 배포 중 오류가 났을 때 가장 먼저 확인할 곳은?
> 3. app.py 를 고친 뒤 배포된 사이트에 반영하려면?
