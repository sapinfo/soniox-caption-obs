# Soniox Captions for OBS

[English](README.en.md) | **한국어**

Soniox API를 사용한 OBS Studio **실시간 자막 + 번역** 플러그인입니다.
한국어로 말하면 자막이 표시되고, 동시에 영어(또는 다른 언어)로 번역된 자막도 함께 표시됩니다.

---

## Soniox란?

[Soniox](https://soniox.com)는 업계 최고 수준의 실시간 음성 인식(STT) API입니다.

- **속도**: 중간 지연시간 249ms — 업계 최상위권
- **정확도**: 단어 오류율(WER) 1.29% — 최고 수준의 정밀도
- **60개 이상 언어 지원**: 한국어, 일본어, 중국어 등 비영어권에서도 동일한 정확도와 속도 제공. 대부분의 경쟁사가 영어 외 언어에서 정확도가 급격히 떨어지는 것과 차별화
- **코드스위칭**: 문장 중간에 언어를 바꿔도 자동 인식 (예: 한국어 → 영어 전환)
- **실시간 번역**: 3,600개 이상 언어 조합의 스트리밍 번역
- **고급 엔드포인팅**: 단순 침묵이 아닌 어조와 의미를 분석하여 발화 완료 시점을 정확히 판단

![Daily.co STT Benchmark - Soniox가 속도와 정확도 모두 최상위권](docs/images/daily-co-benchmark.png)
*출처: [Daily.co (Pipecat) STT 벤치마크](https://daily.co/blog/benchmarking-stt-for-voice-agents)*

> *"대부분의 업계 리더들은 영어 우선(English-first)입니다. 비영어 오디오에서는 정확도가 급락하고 지연시간이 급증합니다. Soniox는 어떤 언어에서든 동일한 최고 수준의 정확도와 속도를 제공하는 유일한 음성 API입니다."*
> — [Soniox Blog](https://soniox.com/blog/soniox-named-best-in-class-for-voice-agents)

## 주요 기능

- **실시간 음성→텍스트** (Soniox stt-rt-v6 모델)
- **실시간 번역** — 말하는 즉시 번역된 자막이 함께 표시 (한↔영, 한↔일, 한↔중 등 63개 언어)
- 단축키 지원 (Properties 열지 않고 시작/중지)
- 네트워크 끊김 시 자동 재연결
- 한중일(CJK) 폰트 지원
- 폰트 크기 조절 가능

## 빠른 시작

### 1. Soniox API 키 발급

[soniox.com](https://soniox.com) 에서 가입 후 결제 수단 등록 및 크레딧 충전 후 API 키를 발급받으세요.

### 2. 다운로드

[**최신 Release 다운로드**](../../releases/latest)

| 플랫폼 | 파일 |
|--------|------|
| macOS (Apple Silicon) | `soniox-caption-obs-x.x.x-macos-arm64.pkg` |
| macOS (Intel) | `soniox-caption-obs-x.x.x-macos-x86_64.pkg` |
| Windows | `soniox-caption-obs-x.x.x-windows-x64.zip` |
| Linux (Ubuntu) | `soniox-caption-obs-x.x.x-x86_64-linux-gnu.deb` |

### 3. 설치

<details>
<summary><b>macOS</b></summary>

1. OBS Studio 종료
2. Mac에 맞는 `.pkg` 다운로드 (Apple Silicon: `macos-arm64`, Intel: `macos-x86_64`)
3. pkg 실행. "확인되지 않은 개발자" 경고가 나오면 **시스템 설정 → 개인정보 보호 및 보안 → 그래도 열기**
4. OBS Studio 실행 → 소스 **+** 목록에 **Soniox Captions** 가 보이면 설치 완료

**제거:** OBS 메뉴 → **File** → **Show Settings Folder** → **plugins** 폴더에서 `soniox-caption-obs.plugin` 삭제
</details>

<details>
<summary><b>Windows</b></summary>

1. OBS Studio 종료
2. `soniox-caption-obs-x.x.x-windows-x64.zip` 다운로드 후 압축 해제
3. 압축을 풀면 나오는 `soniox-caption-obs` 폴더를 통째로 아래 경로에 복사 (폴더가 없으면 생성):
   ```
   C:\ProgramData\obs-studio\plugins\
   ```
   최종 구조:
   ```
   C:\ProgramData\obs-studio\plugins\soniox-caption-obs\bin\64bit\soniox-caption-obs.dll
   C:\ProgramData\obs-studio\plugins\soniox-caption-obs\data\locale\en-US.ini
   ```
   > `ProgramData`는 숨김 폴더입니다. 탐색기 주소창에 `C:\ProgramData` 를 직접 입력하세요.
4. OBS Studio 실행 → 소스 **+** 목록에 **Soniox Captions** 가 보이면 설치 완료
5. 추가 런타임(OpenSSL 등) 설치는 필요 없습니다 (OBS 31 이상, OBS 33.0에서 검증)

**제거:** `C:\ProgramData\obs-studio\plugins\soniox-caption-obs` 폴더 삭제
</details>

<details>
<summary><b>Linux (Ubuntu)</b></summary>

```bash
sudo dpkg -i soniox-caption-obs-x.x.x-x86_64-linux-gnu.deb
```

또는 수동으로 `~/.config/obs-studio/plugins/soniox-caption-obs/` 에 복사
</details>

### 4. 사용법

1. OBS에서 소스 **+** 클릭 → **Soniox Captions** 선택
2. 소스 우클릭 → **속성**:
   - **Soniox API Key** 입력
   - **Audio Source** 에서 마이크 선택 (예: Mic/Aux)
   - **Language** 선택
   - (선택) **Display Mode** 를 Translation 또는 Both로 바꾸고 **Translate To** 선택
   - (선택) **Caption Hold After Speech** — 말이 끝난 뒤 자막을 유지할 시간 (기본 4초, 0 = 다음 발화까지 유지)
3. **Test Connection** 을 눌러 `Test OK! API key is valid.` 가 나오는지 확인 (키가 잘못되면 오류 문구가 표시됨)
4. **Start Caption** 클릭
5. 마이크에 말하면 실시간 자막이 화면에 표시됩니다!

### 단축키

**OBS 설정 → 단축키 → Toggle Soniox Captions** 에서 단축키를 지정하면 Properties를 열지 않고도 시작/중지할 수 있습니다.

---

## 소스 빌드

<details>
<summary>펼치기</summary>

### 사전 요구사항

- CMake 3.28+
- Xcode 16+ (macOS) / Visual Studio 2022 (Windows) / GCC 12+ (Linux)
- OpenSSL 개발 패키지 (Linux만 — macOS/Windows는 자동 다운로드되는 mbedTLS 사용)

### macOS

```bash
cmake --preset macos
cmake --build --preset macos
# 결과물: build_macos/RelWithDebInfo/soniox-caption-obs.plugin
```

### Windows

```bash
cmake --preset windows-x64
cmake --build --preset windows-x64
```

### Linux

```bash
cmake --preset ubuntu-x86_64
cmake --build --preset ubuntu-x86_64
```

모든 의존성(IXWebSocket, nlohmann/json, OBS SDK)은 CMake FetchContent를 통해 자동 다운로드됩니다.

</details>

## 후원

이 프로젝트가 도움이 되셨다면 커피 한 잔 사주세요!

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-FFDD00?style=for-the-badge&logo=buy-me-a-coffee&logoColor=black)](https://buymeacoffee.com/inseokko)

## 라이선스

GPL-2.0 - [LICENSE](LICENSE) 참조
