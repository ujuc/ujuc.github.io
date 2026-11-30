# clean 테마 업그레이드 구현 계획

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** `clean` 테마의 외부 의존성을 최신화하고, 감사에서 확인된 템플릿·SEO·CSS 버그와 부모 저장소 설정·문서·콘텐츠 문제를 함께 정리한다.

**Architecture:** 작업을 배포 경계 기준 5단계로 나눈다. 각 단계는 따로 되돌릴 수 있다. A는 submodule 커밋들과, 그와 결합된 부모 설정을 담은 pointer bump 커밋 하나다. B는 부모 저장소의 설정·문서 정리, C는 404·sitemap, D는 콘텐츠 수정, E는 GitHub 쪽 댓글 이전이다. `develop`에 push하면 곧 운영 배포가 일어나므로, 모든 commit과 push는 사용자 승인을 받은 뒤에만 한다.

**Tech Stack:** Pelican 4.12, Jinja2, Bootstrap 5.3.9 (CSS only), Font Awesome Kit 7.3.1, Pygments ≥2.21, pelican-seo 1.4.0, pelican-sitemap 1.2.2, giscus

**Spec:** 2026-11-30 대화에서 내린 결정과 감사 workflow `wf_04c24db5-f62`의 검증 결과(67건, 반박 0건, 누락 검토 11건). 결정은 다음과 같다.
- 댓글은 giscus만 남기고, 기존 utterances 댓글을 이전한다.
- Font Awesome은 kit을 유지한다. 사용자가 대시보드에서 이미 v7로 올렸다(`"version":"7.3.1"`, `autoA11y.enabled=false`, `v4shim.enabled=true` 확인).
- pelican-seo는 유지하고 연도·월·일 아카이브를 추가한다.
- 추가 범위에 favicon·404·sitemap, 부모 설정·문서 정리, 콘텐츠 수정을 넣는다. 다크 모드는 범위에서 뺀다.

## Global Constraints

- **글 페이지의 `<title>` 문자열은 바꾸지 않는다.** 형식은 `{{ SITENAME }}/{{ article.title }}`이다. giscus가 `data-mapping="title"`로 기존 discussion(#72, #91, #69 등)과 이 문자열을 매칭하기 때문이다. `data-mapping`도 바꾸지 않는다.
- Bootstrap은 5.3.x 안에서만 올린다. 6.0은 alpha다.
- 새 Python 의존성은 `pelican-sitemap` 하나만 추가한다. favicon은 macOS 내장 `sips`로 만든다.
- submodule 커밋과 push를 먼저 하고, 그다음 부모 pointer를 갱신한다. 테마와 결합된 부모 설정은 pointer bump 커밋 안에 같이 넣는다.
- 커밋 메시지는 한국어 Conventional Commit이며 `-다`로 끝낸다(50자 이내). 테마 저장소는 기존 형식인 `feat:`, `style:`을 따른다.
- 롤백 절차는 현재 배포 방식(`peaceiris/actions-gh-pages`, `master` 브랜치)을 전제로 한다. 2026-09-01 Pages 네이티브 전환 계획은 아직 실행되지 않았다. 그 계획을 먼저 실행했다면 롤백 절을 다시 확인한다.
- 사용자에게 아직 묻지 않은 디자인 결정은 화면이나 URL이 바뀌지 않는 쪽을 기본값으로 정하고 "defaulted, confirm on review"로 표시한다.

## Review Focus

1. 따옴표나 `<>`가 들어간 summary와 title이 meta 속성을 깨뜨리지 않아야 한다(`2015/07/25/vim-mouse-mode`). 검증은 Task A3 Step 1에서 한다.
2. 페이지네이션이 첫 페이지·중간 페이지·마지막 페이지, 그리고 tag·category 목록에서 모두 존재하는 URL로 이동해야 한다. 검증은 Task A4 Step 1에서 한다.
3. 아카이브 경로 `/2025/`, `/2025/10/`, `/2025/10/29/`가 실제로 열려야 한다. 지금 pelican-seo breadcrumb이 가리키지만 404인 경로다. 검증은 Task A6 Step 1에서 한다.
4. 테마 변경 전후로 글 페이지의 `<title>`과 giscus `data-category`·`data-mapping` 값이 바이트 단위로 같아야 한다. 검증은 Task A6 Step 4에서 한다.
5. RST `.. code::` 블록(9개 페이지)에도 하이라이트가 적용되고, Markdown 코드 블록의 색이 깨지지 않아야 한다. 검증은 Task A2 Step 1과 Step 4에서 한다.

## 검증 환경 (모든 Task 공통)

```bash
W=${TMPDIR:-/tmp}/clean-upgrade      # 세션과 무관하게 유지되는 작업 디렉터리
build() { rm -rf "$W/$1"; uv run pelican content -s publishconf.py -o "$W/$1" -q; }
# 시각 확인용: 절대 URL이 운영 사이트로 나가지 않도록 SITEURL을 덮어쓴다
build_local() { rm -rf "$W/local"; uv run pelican content -s publishconf.py -o "$W/local" -q -e 'SITEURL="http://localhost:8000"'; (cd "$W/local" && python3 -m http.server 8000); }
```

- pelican-seo가 HTML을 다시 직렬화하므로 속성 순서가 원본과 다르다(`content=`가 `name=`보다 앞에 온다). grep 검사는 속성 순서에 기대지 않게 작성한다. 예: `grep -o '<meta[^>]*og:type[^>]*>'`.
- `uv run cli preview`는 pelicanconf로 빌드하므로 giscus·GA·광고가 나오지 않는다. 댓글이나 head를 확인할 때는 `build_local`을 쓴다.

---

## Phase A — 테마(submodule)와 결합된 부모 설정

### Task A0: 브랜치와 기준 빌드

**Files:** 없음

- [ ] **Step 1:** `git -C clean switch -c feat/upgrade-2026-11`과 `git switch -c feat/clean-theme-upgrade`로 두 저장소에 브랜치를 만든다.
- [ ] **Step 2:** `build before`를 실행한다. 기대 결과는 경고 0건, 글 137개다.
- [ ] **Step 3:** 이후 각 Task의 검증 명령을 `$W/before`에 먼저 실행해 실패하는 출력을 기록해 둔다. 이 기록이 실패하는 테스트 역할을 한다.

### Task A1: head 자산 정리 (Bootstrap, 폰트 로딩)

**Files:**
- Modify: `clean/templates/_include/head.html:3-5`
- Delete: `clean/templates/_include/js.html`
- Modify: `clean/templates/shell.html` (include `_include/js.html` 줄 삭제)
- Modify: `clean/static/css/style.css:1-19`
- Modify: `clean/static/css/pygments.css:1-7`

- [ ] **Step 1: 실패하는 검사**

```bash
grep -c 'bootstrap.bundle' "$W/before/index.html"        # 지금 2 → 목표 0
grep -c 'bootstrap@5.3.9' "$W/before/index.html"         # 지금 0 → 목표 1
grep -o '@import' clean/static/css/*.css | wc -l          # 지금 4 → 목표 0
grep -c 'font-display' clean/static/css/style.css         # 지금 0 → 목표 2
```

- [ ] **Step 2: Bootstrap**: JS 번들 두 개(`head.html:4`, `js.html:2`)를 모두 지운다. 빌드 결과 어디에도 `data-bs-*`가 없으므로 JS 컴포넌트를 쓰는 곳이 없다. CSS는 다음으로 바꾼다.
  `https://cdn.jsdelivr.net/npm/bootstrap@5.3.9/dist/css/bootstrap.min.css`, `integrity="sha384-yEPZ7jP9S0QKiUQ0m3jjsO4ProIW7wvR9gXkI7JOGa2XVsw53Yke2bsdkBbjmmiX"`
- [ ] **Step 3: 폰트**: CSS의 `@import` 네 개를 모두 지운다(pstatic D2Coding 2MB 포함). 대신 `head.html` 스타일시트 위에 다음을 넣는다.
  - `preconnect` 두 개: `https://fonts.googleapis.com`, `https://fonts.gstatic.com` (crossorigin)
  - Google Fonts `<link>` 하나: `https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;700&family=Nanum+Gothic+Coding:wght@400;700&family=Ubuntu+Mono:ital,wght@0,400;0,700;1,400;1,700&display=swap`
  - `pygments.css`의 `--code-font`는 `'Ubuntu Mono', 'Nanum Gothic Coding', monospace`로 바꾼다.
  - `style.css`의 ChusaLove·Binggrae `@font-face` 두 곳에 `font-display: swap;`을 넣는다.
- [ ] **Step 4:** `build after`를 실행하고 Step 1의 검사가 모두 목표값인지 확인한다. 이어서 `build_local`로 nav·제목·본문 글꼴이 이전과 같아 보이는지, 콘솔에 SRI 오류가 없는지 본다.

### Task A2: 코드 하이라이트 (RST 블록 적용, 코드 글꼴)

**Files:**
- Modify: `clean/static/css/pygments.css` (토큰 규칙 재생성)
- Modify: `clean/static/css/style.css:73-79` (전역 table 규칙)

- [ ] **Step 1: 실패하는 검사**: 아래 9개 페이지의 `<pre class="code ...">`는 `.highlight` 조상이 없어서 토큰 색이 하나도 적용되지 않는다. `grep -c 'pre.code' clean/static/css/pygments.css`의 결과가 0인 것을 확인한다.
  `2014/11/09/nabi-toolbar-in-tray-on-ubuntu`, `2015/02/13/openstack-commit`, `2015/02/26/oh-my-vim-error-osx`, `2015/03/01/clojure-development-env`, `2015/03/04/git-ftp`, `2015/04/23/status-bar-&-title-bar-숨기기`, `2015/05/13/edison-초기-설정`, `2015/05/14/edison-pip-install-error`, `2015/06/14/centos-7-에서-zabbix-server-에러`
- [ ] **Step 2:** 토큰 규칙을 Pygments 내장 `dracula` 스타일로 다시 만든다. 파일 머리의 `:root`/`--code-font` 블록과 `.highlight` 박스 규칙(배경, padding, radius)은 그대로 두고, 박스 규칙의 selector에 `pre.code`를 추가한다.
  `uv run python -c "from pygments.formatters import HtmlFormatter; print(HtmlFormatter(style='dracula').get_style_defs(['.highlight','pre.code']))"`
  색이 약간 달라질 수 있다(defaulted, confirm on review).
- [ ] **Step 3:** `.highlight pre, .highlight code, pre.code { font-family: var(--code-font); }`를 추가한다. 지금은 `--code-font`가 실제 코드 텍스트에 닿지 않는다. 전역 `table, th, td` 규칙은 `.article-text table:not(.footnote)`로 범위를 좁히고 `background: white`를 지운다. `.highlighttable td { border: 0; background: transparent; }`도 추가한다.
- [ ] **Step 4:** `build_local`을 실행해 `2015/03/04/git-ftp`(RST)와 `2025/10/29/배포-나는-어떻게-구성했나`(Markdown)의 코드 색과 글꼴을 이전 스크린샷과 비교한다.

### Task A3: `shell.html` meta·SEO 수정 (`<title>`은 동결)

**Files:**
- Modify: `clean/templates/shell.html:7-44`
- Modify: `clean/templates/_include/head.html` (favicon link)
- Modify: `clean/templates/page.html:3-5` (죽은 `article_head` 블록 삭제)

**Interfaces:**
- Consumes: 부모 설정 `USER_LOGO_URL`(삭제하지 않고 유지), 새로 추가하는 `TWITTER_USERNAME = "ujuc"`(Task A6)
- Produces: shell.html의 `{% block head %}{% endblock %}`. `<head>` 안에서 head.html include 바로 뒤에 둔다.

- [ ] **Step 1: 실패하는 검사**

```bash
f="$W/before/2015/07/25/vim-mouse-mode/index.html"
grep -c '&#34;mouse&#34;' "$f"                                   # 지금 0 → 목표 ≥1
grep -o '<meta[^>]*og:type[^>]*>' "$W/before/2025/10/29/배포-나는-어떻게-구성했나/index.html"   # 지금 website → 목표 article
grep -c 'og:image' "$W/before/index.html"                       # 지금 0 → 목표 1
grep -c 'og:title' "$W/before/index.html"                       # 지금 0 → 목표 1
grep -c 'keyward\|inLanguage\|itemprop\|shrink-to-fit' "$f"     # 지금 >0 → 목표 0
```

- [ ] **Step 2:** `|striptags`가 쓰인 meta 7곳 모두에 `|e`를 붙인다. `article.tags|join(',')`과 `article:tag`의 `{{ tag }}`에도 `|e`를 붙인다.
- [ ] **Step 3:** 다음을 수정한다.
  - `og:type`: article이면 `article`, 그 밖에는 `website`
  - `og:image`·`twitter:image`: 공통으로 `{{ SITEURL }}/{{ USER_LOGO_URL }}`
  - `twitter:site`: `@{{ TWITTER_USERNAME }}`
  - `inLanguage`: 지우고 `og:locale`=`ko_KR`로 대체
  - `itemprop` 두 줄: 삭제
  - `keyward`: `keywords`로 수정
  - `shrink-to-fit=no`: 삭제
  - else 분기의 하드코딩 description: `SITESUBTITLE`로 바꾸고, `og:title`(SITENAME)·`og:description`·`og:url`(`{{ SITEURL }}/{{ output_file }}`)을 추가
- [ ] **Step 4:** `<title>` 블록은 건드리지 않는다. 목록 페이지의 제목이 같은 문제(SEO-08)는 후속 작업으로 넘긴다. `head.html`에는 `<link rel="icon" href="{{ SITEURL }}/favicon.ico">`와 `<link rel="apple-touch-icon" href="{{ SITEURL }}/apple-touch-icon.png">`를 추가한다. 파일 자체는 Task A6에서 만든다.
- [ ] **Step 5:** `build after`를 실행하고 Step 1의 검사가 모두 목표값인지 확인한다.

### Task A4: 템플릿 버그 (pagination, tags, archives, footer, 블록, 접근성)

**Files:**
- Modify: `clean/templates/_include/pagination.html` (전체 재작성)
- Modify: `clean/templates/tags.html:7-23`
- Modify: `clean/templates/archives.html`
- Modify: `clean/templates/_include/footer.html`
- Modify: `clean/templates/_include/title.html:11`
- Modify: `clean/templates/tag.html`, `clean/templates/category.html` (`header` 블록 삭제)

- [ ] **Step 1: 실패하는 검사**

```bash
grep -rc 'STIEURL' clean/templates | grep -v ':0'                       # 지금 2 → 목표 없음
grep -o 'rel="\(next\|prev\)"[^>]*>' "$W/before/index.html"              # 지금 href 없는 a에만 붙음 → 목표 href가 있는 a에만
grep -c 'text-right\|http://creativecommons\|http://getpelican' "$W/before/index.html"   # 지금 3 → 목표 0
grep -c 'aria-label' "$W/before/index.html"                             # 지금 0 → 목표 ≥2 (소셜)
```

  링크 검사: after 빌드의 `index.html`, `index2.html`, 마지막 `indexN.html`, 그리고 tag 페이지 하나에서 pagination href를 뽑는다. 각 href에서 `https://ujuc.github.io/` 앞부분을 지운 경로가 `$W/after`에 실제 파일로 있어야 한다.
- [ ] **Step 2: pagination**: `<nav aria-label="pagination"><ul class="pagination">`로 감싼다. 링크는 `{{ SITEURL }}/{{ articles_previous_page.url }}`과 `articles_next_page.url`을 쓴다. Pelican의 `writers.py`가 `{key}_previous_page`와 `{key}_next_page`를 context에 넣어 준다. `rel`은 href가 있는 링크에만 붙이고, 비활성 항목은 `<span aria-disabled="true">`로 바꾼다. sun 아이콘 `<a>`는 `<li aria-hidden="true">`로 바꾼다. 라벨 Next/Prev와 아이콘 방향은 그대로 둔다(defaulted, confirm on review).
- [ ] **Step 3: tags.html**: 수동으로 행을 나누는 로직을 지운다. `<div class="row row-cols-3">` 안에서 `{% for %}<div class="col article-tag">`만 돌린다. `STIEURL`은 `SITEURL`로 고친다.
- [ ] **Step 4: archives.html**: `{% for year, items in dates|groupby('date.year')|reverse %}` 한 번으로 바꾼다. Pelican은 `period_archives.html`이 없으면 이 템플릿으로 연·월·일 아카이브를 렌더링하고, 이때 `dates`는 해당 기간의 글만 담는다. 그래서 별도 템플릿이 필요 없다. 하드코딩된 하한 2011이 사라지고 빈 연도 헤더도 나오지 않는다.
- [ ] **Step 5: footer**: `row text-right`를 `text-end`로 바꾼다(`.row`는 삭제). 링크 두 개를 `https://creativecommons.org/licenses/by-sa/4.0/`과 `https://getpelican.com/`으로 바꾼다. 아이콘 `fa-closed-captioning`은 `fa-brands fa-creative-commons`로 바꾼다.
- [ ] **Step 6: 블록과 접근성**
  - `title.html`의 소셜 `<a>`에 `aria-label="{{ name }}"`을 추가한다.
  - tag.html·category.html의 `{% block header %}`(한 번도 렌더링된 적 없는 배너)는 삭제한다. 표시하지 않는 쪽이 기본값이다(defaulted, confirm on review).
  - `{% block head %}`는 Task A3에서 만든 블록으로 그대로 둔다. CATEGORY/TAG feed 설정이 None이라 출력은 없다.
  - `article_tag` 클래스는 `article-tag`로 통일한다(article.html, page.html).
- [ ] **Step 7:** `build after`를 실행하고 Step 1의 검사와 링크 검사를 통과하는지 확인한다. `build_local`에서 tags 3열 그리드와 footer 오른쪽 정렬을 눈으로 확인한다.

### Task A5: CSS 정리, giscus 설정, 테마 문서

**Files:**
- Modify: `clean/static/css/style.css` (31-37, 68-71, 81-83, 204-223)
- Modify: `clean/templates/_include/giscus.html`
- Delete: `clean/templates/_include/utterances.html`
- Modify: `clean/templates/article.html:38-40`
- Modify: `clean/CLAUDE.md`, `clean/README.md`

- [ ] **Step 1:** 링크 스타일: `a:hover`를 기존 selector에서 빼고 `a:hover, a:focus-visible { text-decoration: underline; }`를 추가한다.
- [ ] **Step 2:** 대비: footer 색 `#93a1a1`을 `#6c757d`(4.69:1)로, blockquote 색 `#649098`을 `#4a6f76`(5.49:1)으로 바꾼다.
- [ ] **Step 3:** 죽은 selector를 정리한다.
  - `#social`을 `[id^="social-"]`로 바꾼다.
  - `article div.gist`를 삭제한다.
  - `.svg-inline--fa`는 FA v7 kit에서도 쓰이므로 유지한다. `build_local`에서 nav·메타·pagination 아이콘 간격을 확인한다. kit이 v7 fixed-width로 이미 운영 중이므로 지금 운영 화면과 비교한다.
- [ ] **Step 4:** giscus: `data-lang="ko"`와 `data-loading="lazy"`를 추가한다. 둘 다 giscus `client.ts`가 지원하고 `locales/ko`도 있음을 확인했다. 변수 이름 `GISUS_CATEGORY(_ID)`는 `GISCUS_CATEGORY(_ID)`로 바꾼다. 부모 설정도 Task A6에서 같이 바꾼다. utterances include 분기와 `utterances.html`은 삭제한다.
- [ ] **Step 5:** `clean/CLAUDE.md`의 Typography, CSS Variables, Framework, Directory Structure 절을 실제 상태에 맞춘다. 실제 본문 글꼴은 Nanum Gothic Coding 0.9rem이다. Bootstrap은 CSS only, FA는 kit v7이며, `js.html`과 `utterances.html`은 삭제됐다. CDN SRI 정책도 한 줄 추가한다: "버전이 고정된 jsDelivr 리소스만 SRI를 쓰고, FA kit·giscus·gtag·adsense는 구조상 SRI를 쓸 수 없다". `README.md`의 링크는 `https://fontawesome.com/`과 `https://getbootstrap.com/`으로 바꾼다. 이 두 파일은 `ujuc:generate-agent-docs` 스킬로 수정한다.
- [ ] **Step 6:** submodule 커밋. 승인을 받은 뒤 Task A1~A5를 2~4개 커밋으로 나눠 `clean`에 커밋한다. 예: `feat: Bootstrap 5.3.9로 올리고 미사용 JS를 제거하다`, `fix: meta 속성 escape와 OG 태그를 바로잡다`, `fix: pagination과 tags 그리드를 고치다`, `style: 코드 하이라이트와 대비를 정리하다`. push도 승인을 받은 뒤 한다.

### Task A6: 부모 pointer bump (결합 설정 포함)

**Files:**
- Modify: `pelicanconf.py` (archive 설정, `TWITTER_USERNAME`, favicon `EXTRA_PATH_METADATA`)
- Modify: `publishconf.py:25-30` (`UTTERANCES` 삭제, `GISCUS_*` 이름 변경)
- Create: `content/img/favicon.ico`, `content/img/apple-touch-icon.png`
- Modify: `clean` (gitlink)

- [ ] **Step 1: 실패하는 검사**: `$W/before`에서 `ls "$W/before/2025/index.html" "$W/before/2025/10/index.html" "$W/before/2025/10/29/index.html" "$W/before/favicon.ico"`를 실행하면 모두 없다고 나온다.
- [ ] **Step 2:** `pelicanconf.py`에 다음을 추가한다. 패턴은 `ARTICLE_URL` 구조와 같다.
  `YEAR_ARCHIVE_SAVE_AS = "{date:%Y}/index.html"`, `YEAR_ARCHIVE_URL = "{date:%Y}/"`, MONTH(`{date:%Y}/{date:%m}/`)·DAY(`{date:%Y}/{date:%m}/{date:%d}/`)도 같은 방식으로 추가한다. `TWITTER_USERNAME = "ujuc"`도 추가한다.
- [ ] **Step 3:** favicon은 `sips -z 32 32 -s format ico content/img/logo.jpg --out content/img/favicon.ico`과 `sips -z 180 180 -s format png content/img/logo.jpg --out content/img/apple-touch-icon.png`로 만든다. `EXTRA_PATH_METADATA = {"img/favicon.ico": {"path": "favicon.ico"}, "img/apple-touch-icon.png": {"path": "apple-touch-icon.png"}}`를 추가한다. `publishconf.py`에서는 `UTTERANCES = True` 줄을 지우고 `GISUS_`를 `GISCUS_`로 바꾼다.
- [ ] **Step 4: 동결 검사**

```bash
build after
for d in before after; do grep -rh -A1 '<title>' "$W/$d"/20*/*/*/*/index.html > "$W/$d.titles"; done
diff "$W/before.titles" "$W/after.titles" && echo TITLES-OK
grep -rho 'data-\(category\|category-id\|mapping\|repo-id\)="[^"]*"' "$W/after"/2025/*/*/*/index.html | sort -u   # before와 같은 4개 값
grep -rc 'utteranc' "$W/after"/20*/*/*/*/index.html | grep -v ':0' | wc -l        # 0
```

  기대 결과: `TITLES-OK`, Step 1의 파일 4개가 존재, giscus 값 변화 없음.
- [ ] **Step 5:** `git add clean pelicanconf.py publishconf.py content/img/favicon.ico content/img/apple-touch-icon.png`를 실행하고 `chore(theme): clean 테마를 업그레이드하다`로 커밋한다. 커밋과 push 모두 승인을 받은 뒤 한다. push 전에 submodule SHA가 origin에 있는지 `git -C clean branch -r --contains HEAD`로 확인한다.

## Phase B — 부모 설정·문서 정리

### Task B1: 쓰지 않는 설정과 고아 출력 제거

**Files:** Modify `pelicanconf.py`, `publishconf.py:22`

- [ ] **Step 1: 실패하는 검사**: `ls "$W/before/author/" "$W/before/pages.html"`을 실행하면 author 페이지 약 28개와 빈 pages.html이 있다.
- [ ] **Step 2:** 다음 설정을 삭제한다.
  - `BMC_CODE`, `LINKS = ()`, `DISPLAY_PAGES_ON_MENU`, `AUTHORS = {}`
  - `PYGMENTS_RST_OPTIONS`: 적용되는 글이 없다.
  - DIRECT_TEMPLATES의 `"pages"`와 `PAGES_SAVE_AS`: content/pages가 비어 있다. 나중에 page를 추가하는 커밋에서 되살린다(defaulted, confirm on review).

  `AUTHOR_SAVE_AS = ""`를 추가한다. `USER_LOGO_URL`은 og:image와 favicon이 쓰므로 그대로 둔다.
- [ ] **Step 3:** `build after`를 실행해 `author/`와 `pages.html`이 없는지, 경고가 0건인지 확인한다. 그다음 커밋한다: `chore(config): 쓰지 않는 Pelican 설정을 정리하다`.

### Task B2: 부모 `CLAUDE.md` 갱신

**Files:** Modify `CLAUDE.md` (`ujuc:generate-agent-docs` 스킬로 수정)

- [ ] **Step 1:** 37행 `git submodule foreach git pull origin main`을 삭제한다. 36행과 같은 일을 하고, 브랜치 이름도 틀렸다(실제는 `master`).
- [ ] **Step 2:** 73행 "Buy Me a Coffee"를 삭제하고 댓글 시스템 설명을 "Giscus"로 바꾼다. 아카이브 경로와 sitemap 기능도 반영한다.
- [ ] **Step 3:** 테마 업그레이드 순서 메모를 3~4줄로 추가한다: submodule 커밋과 push → 부모 pointer bump → `<title>`과 giscus mapping은 동결. 그다음 커밋한다: `docs: CLAUDE.md를 현재 구성에 맞추다`.

## Phase C — 404, sitemap

### Task C1: 404 페이지

**Files:** Create `content/pages/404.md`

- [ ] **Step 1:** 메타데이터는 `Title: 페이지를 찾을 수 없습니다`, `Status: hidden`, `Save_as: 404.html`, `URL: 404.html`로 한다. 본문에는 홈·아카이브 링크를 둔다. 기존 `page.html`로 렌더링된다.
- [ ] **Step 2:** `build after` 후 `test -f "$W/after/404.html"`와 CSS 링크가 절대 URL인지 확인한다(`grep -c 'https://ujuc.github.io/theme/css' "$W/after/404.html"`의 결과가 2). 그다음 커밋한다: `feat(content): 404 페이지를 추가하다`.

### Task C2: sitemap과 robots.txt

**Files:** Modify `pyproject.toml`, `uv.lock`, `pelicanconf.py` (PLUGINS, SITEMAP), `publishconf.py`

- [ ] **Step 1: 실패하는 검사**: `test -f "$W/before/sitemap.xml"`이 실패하고, `grep -c Sitemap "$W/before/robots.txt"`의 결과가 0이다.
- [ ] **Step 2:** `uv add pelican-sitemap`을 실행한다. Python 3.15와 Pelican 4.12에서 1.2.2로 해석되는 것을 확인했다. `PLUGINS = ["seo", "sitemap"]`으로 바꾸고 다음 설정을 넣는다.
  `SITEMAP = {"format": "xml", "exclude": ["^author/", "^tag/", r"index\d+\.html$", r"^404\.html$"]}`
  `publishconf.py`에는 `SEO_ENHANCER_SITEMAP_URL = SITEURL + "/sitemap.xml"`을 넣는다. pelican-seo의 `run_robots_file`이 이 값을 robots.txt에 기록한다.
- [ ] **Step 3:** `build after`를 실행하고 sitemap.xml에 글 URL 137개 이상이 들어갔는지, robots.txt에 `Sitemap: https://ujuc.github.io/sitemap.xml`이 있는지 확인한다. `uv sync --locked`도 통과해야 한다(CI와 같은 조건). 그다음 커밋한다: `feat(seo): sitemap을 생성하다`.

## Phase D — 콘텐츠 수정

### Task D1: 코드 블록 언어 지정

**Files:** 아래 11개 글의 원본(`content/blog/**`)이다. 숫자는 `class="err"` 토큰 수다.

`2020/02/02/git-commit-message-template-man-deul-gi`(64), `2018/03/01/rsyslog_-_templates`(13), `2016/02/20/git-vender`(12), `2014/11/14/google-cloud-platform-google-cloud-endpoints`(8), `2017/07/20/commnets_in_markdown`(4), `2018/11/17/psr-1:_basic_coding_standard`(3), `2014/04/07/python-paramiko`(3), `2019/09/28/toml_0.5.0_release`(2), `2017/02/08/direnv`(2), `2024/10/03/github-actions-왜-컨테이너에-복사를-못하니`(1), `2020/02/19/macos-e-seo-gpg-ki-seo-myeong-sil-pae`(1)

- [ ] **Step 1:** 글마다 `.err`가 생기는 fence를 찾아 올바른 lexer나 `text`로 바꾼다. 커밋 793b198fa, 1a4df9ae6과 같은 방식이다.
- [ ] **Step 2:** `build after` 후 `grep -rl 'class="err"' "$W/after"/20*`의 결과가 0건이어야 한다. lexer가 틀린 것이 아니라 내용이 정말 틀린 경우라 남겨야 한다면, 그 줄만 남기고 이유를 기록한다. 그다음 커밋한다: `fix(content): 코드 블록 언어를 바로잡다`.

### Task D2: 깨진 이미지와 alt

**Files:**
- `content/blog/2015/12-16-git-flow-githug-flow-gitlab-flow.md:169,176,182` (about.gitlab.com 이미지 3개, 404)
- `content/blog/2017/11-18-*netplan.md:31` (wiki.ubuntu.com, 응답 확인 안 됨)
- alt 누락: `2019/12-25-iterm_shortcut_seor-jeong.md:17`, `2022/12-29-adieu-2022-bienvenue-2023.md:33`, `2019/12-28-adieu_2019_bienvenue_2020.md:145,153`

- [ ] **Step 1:** GitLab 이미지 3개는 현재 GitLab 문서의 도식 링크로 바꾸거나, 라이선스를 확인한 뒤 `content/img/2015/12-16/`에 사본을 둔다. 어느 쪽인지는 실행할 때 사용자에게 확인한다.
- [ ] **Step 2:** netplan 이미지는 `curl -sSI -m 30`으로 다시 확인한다. 404이면 Step 1과 같은 방식으로 처리한다.
- [ ] **Step 3:** raw `<img>` 4개에 의미 있는 `alt`를 추가한다. 그다음 커밋한다: `fix(content): 깨진 이미지와 alt를 고치다`.

## Phase E — 댓글 이전 (GitHub UI, 되돌릴 수 없음)

> issue를 discussion으로 바꾸는 작업은 GitHub UI에서만 할 수 있고 되돌릴 수 없다. 모든 Step은 사용자가 직접 실행하거나, 항목별로 명시적 승인을 받은 뒤 진행한다. 이름을 바꿀 때 쓰는 제목은 손으로 입력하지 말고 Task A6의 `$W/after.titles`에서 복사한다.

### Task E1: utterances issue → giscus discussion, utterances-bot 제거 (#70)

목표는 issue #70 "utterances-bot 제거"(본문: "utterances-bot에 더 이상 댓글을 입력하지 못하도록 막는다")를 끝내는 것이다. 댓글의 기본 저장소는 giscus Discussions다. utterances-bot이 만든 issue는 아래 4개가 전부다(2026-11-30 GraphQL로 author가 `utterances-bot`인 issue를 조회). 모두 `issue-term="url"` 방식이고, 해당 글은 현재 URL에 그대로 있다. Task A5에서 테마의 utterances 위젯이 빠지므로, **Step 1~4는 Phase A pointer bump를 push하기 전에 끝낸다.** 운영 중인 이전 테마에도 giscus가 이미 같은 title 매핑으로 붙어 있어서, discussion으로 변환하는 즉시 댓글이 giscus 위젯에 나타난다. 이 순서를 지키면 4개 글(댓글 11개)의 댓글이 보이지 않는 공백이 생기지 않는다(최종 리뷰 TPL-COMMENT-WINDOW). 이름을 바꿀 때 쓰는 `$W/after.titles`는 로컬 빌드 산출물이라 배포 전에도 쓸 수 있다.

| Issue | 댓글 | 글 | 처리 |
|---|---|---|---|
| #68 | 1 | 2020/02/02/git-commit-message-template-man-deul-gi | discussion으로 변환한 뒤 이름을 `잘 밤에 쓸데없는 생각하기/<글 제목>`으로 바꾼다 |
| #42 | 1 | 2019/12/25/iterm_shortcut_seor-jeong | 위와 같음 |
| #37 | 1 | 2017/02/08/direnv | 위와 같음 |
| #49 | 8 | 2020/02/19/macos-e-seo-gpg-ki-seo-myeong-sil-pae | 기존 discussion #72를 삭제한 뒤 변환하고 이름을 바꾼다(Step 3) |

- [ ] **Step 1:** 각 issue에서 "Convert to discussion"을 실행한다. 카테고리는 `General`(`GISCUS_CATEGORY`)로 둔다.
- [ ] **Step 2:** 변환된 discussion의 이름을 `$W/after.titles`에 있는 해당 글의 `<title>` 문자열로 바꾼다. 앞뒤 공백은 지운다.
- [ ] **Step 3: #49 충돌 처리 (2026-11-30 결정: #72 삭제)**: 같은 글에 giscus discussion #72(`잘 밤에 쓸데없는 생각하기/맥에서 gpg 키 서명 실패`, 댓글 1개)가 이미 있다. 같은 title 키를 두 discussion이 가질 수 없으므로 #72를 삭제하고 #49를 매핑 키로 쓴다. 순서는 다음과 같다.
  1. 사용자가 #72의 본문과 댓글을 백업하고, 끝났다고 알려 준다.
  2. 사용자의 명시적 승인을 받은 뒤 #72를 삭제한다. 삭제는 되돌릴 수 없다. `gh api graphql -f query='mutation{deleteDiscussion(input:{id:"<#72 node id>"}){discussion{number}}}'`을 쓰거나 GitHub UI에서 직접 지운다.
  3. 그다음 #49를 Step 1과 Step 2의 방식으로 변환하고 이름을 바꾼다. #72를 먼저 지우지 않으면 같은 제목이 두 개가 되어 giscus 매칭이 모호해진다.
- [ ] **Step 4:** 이미 고아가 된 giscus discussion 두 개를 함께 고친다. 제목의 `...` 때문에 현재 `<title>`과 맞지 않는다. #60(`잘 밤에 쓸데없는 생각하기.../Git flow, GitHub flow, GitLab flow`, 댓글 3개)과 #66(`잘 밤에 쓸데없는 생각하기.../[번역] Tig Manual`, 댓글 1개)의 이름을 현재 `<title>` 문자열로 바꾼다. #66 본문의 URL은 2016년 글(`/2016/02/10/tig-manual/`)이므로 제목은 `Tig Manual 2.6.0`이 아니라 `잘 밤에 쓸데없는 생각하기/Tig Manual`이다. (2026-11-30 완료: #72 삭제, #60·#66 이름 변경)
- [ ] **Step 5:** Step 1~4를 마친 뒤 운영 사이트(아직 이전 테마)의 위 6개 글에서 giscus 위젯에 댓글이 나오는지 확인한다. 그다음 Phase A를 push하고, 배포 후 다시 확인한다.
- [ ] **Step 6: utterances-bot 제거**: 사용자가 GitHub에서 직접 한다. `https://github.com/settings/installations`에서 utterances 앱을 찾아 Configure를 연다. 이 저장소만 쓰고 있으면 Uninstall을, 다른 저장소도 쓰고 있으면 Repository access에서 `ujuc/ujuc.github.io`만 뺀다. 앱을 제거해도 이미 변환한 discussion은 그대로 남는다.
- [ ] **Step 7:** `gh api graphql`로 author가 `utterances-bot`이고 열려 있는 issue가 0개인지 확인한다. 그다음 #70에 처리 내역(변환한 discussion 번호, 앱 제거)을 댓글로 남기고 닫는다. 댓글과 닫기는 각각 승인을 받은 뒤 한다.

---

## 롤백

| 범위 | 방법 |
|---|---|
| Phase A 전체 | `develop`에서 `git revert <pointer-bump-commit>` 후 push(재빌드·재배포). 테마 저장소는 그대로 둬도 된다. |
| 긴급 | `master`의 마지막 `deploy:` 커밋을 revert하고 push하면 재빌드 없이 이전 산출물이 서빙된다. 다음 develop 배포가 이를 덮어쓰므로 develop revert도 반드시 같이 한다. |
| B, C, D | 커밋 단위로 revert한다. C2는 `uv.lock`까지 함께 되돌린다. |
| FA v7 | kit 대시보드에서 Version을 6.x로 되돌린다(git 밖). |
| Phase E | 되돌릴 수 없다. issue를 discussion으로 바꾼 것과 #72 삭제는 원복할 수 없고, discussion 이름 변경과 utterances 앱 제거만 원복할 수 있다. #72는 사용자 백업에서만 복원할 수 있다. |

## 후속 작업 (이번 범위 밖)

- 다크 모드: Bootstrap `data-bs-theme` 자동 전환과 giscus `preferred_color_scheme` 연동(css-15). 별도 PR로 한다.
- 목록 페이지 `<title>` 차별화(SEO-08). 글 페이지 형식은 동결된 상태로 둔다.
- pelican-seo JSON-LD의 `datePublished`가 ISO 8601이 아니고, breadcrumb에 `Index` 항목이 있는 문제(SEO-07 잔여). 플러그인 쪽 수정이 필요하다.
- `PAGINATION_PATTERNS`: `iterm`과 `iTerm2`의 `{name}{number}.html` 충돌 가능성(MISS-10). URL이 바뀌므로 별도로 결정한다.
- mermaid 12 고정 또는 플러그인 교체(DEP-08, css-16). 지금은 `@11`이고, 쓰는 글은 1개다.
- CSP: GitHub Pages에서는 헤더를 설정할 수 없다(MISS-06). print 스타일(MISS-09).
- 접근성·구조: `<em>` 아이콘을 `<i aria-hidden>`으로 바꾸기, `<main>`/`<h1>`, container 중첩, IBM Plex Sans KR. 모두 화면이 바뀌는 작업이다(A11Y-02, TPL-09, css-06).
- nav MENU의 `/` 하드코딩이 RELATIVE_URLS(dev)를 무시하는 문제(F11).
- `pages.html`의 그룹핑 버그(TPL-06): Task B1에서 생성을 끈다. 다시 켤 때 `groupby('category.name')`으로 고친다.

## 감사 항목 처리표

| 처리 | 감사 ID |
|---|---|
| A1 | DEP-01, DEP-02, DEP-09, DEP-10, UPG-01, css-03, css-04, css-05, css-14, F01 |
| A2 | css-01, css-02, css-10 |
| A3 | SEO-01~06, F03, TPL-07, MISS-02(링크), MISS-08, SEO-03(USER_LOGO_URL 유지 → F08 일부 기각) |
| A4 | TPL-01~05(라벨은 기본값), DEP-03, DEP-06, UPG-02, css-13, F02, F04, A11Y-01, MISS-07, css-12(태그 클래스) |
| A5 | css-07, css-08, css-09, css-12, DEP-04(검증만, 이미 v7), DEP-05(기각: 정상 alias), DEP-07, DEP-11, CMT-01, F09, F10, F13, MISS-04(lang·loading), MISS-05(FA kit defer는 기각: 아이콘 FOUC 발생) |
| A6 | F05, F15, MISS-02(파일), TPL-03 동결 검사 |
| B | CFG-01, css-11, F06, TPL-08, F07, TPL-06(생성 끄기), F08(USER_LOGO_URL 제외), F12, F14 |
| C | MISS-01, MISS-03 |
| D | css-17, MISS-11 |
| E | DEP-07, CMT-01, F10(이전 부분), issue #70 |
| 변경 없음 | DEP-12(gtag·adsense는 Google이 관리) |
| 후속 | css-06, css-15, css-16, DEP-08, SEO-07(잔여), SEO-08, A11Y-02, TPL-09, F11, MISS-06, MISS-09, MISS-10 |
