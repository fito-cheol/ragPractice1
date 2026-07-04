# Mermaid 11 생성 규칙

## 기준

- Mermaid 공식 문서의 Mermaid 11 문법을 기준으로 한다.
- MVP에서는 `flowchart`와 `sequenceDiagram`만 지원한다.
- 백엔드는 응답 필드 `mermaid_code`에 Mermaid 코드만 넣는다.
- 프론트엔드는 Mermaid 11 CDN을 사용한다.

## 공식 참조

- Mermaid 공식 소개: https://mermaid.js.org/intro/
- Flowchart 문법: https://mermaid.js.org/syntax/flowchart.html
- Sequence Diagram 문법: https://mermaid.js.org/syntax/sequenceDiagram.html
- Mermaid 설정 문서: https://mermaid.js.org/config/schema-docs/config.html

## 공통 출력 규칙

- 코드블록 마크다운을 포함하지 않는다.
- 설명문, 주석, 접두 문장 없이 Mermaid 코드만 출력한다.
- 첫 줄은 반드시 다이어그램 타입으로 시작한다.
- 허용되는 첫 줄:
  - `flowchart TD`
  - `sequenceDiagram`
- HTML 태그, `<script>`, 링크 클릭 문법, 사용자 입력 기반 스타일 주입을 사용하지 않는다.
- 노드와 메시지 텍스트는 짧고 명확하게 쓴다.
- Mermaid 파싱을 깨뜨릴 수 있는 불필요한 특수문자를 피한다.

## Flowchart 규칙

- 기본 방향은 `flowchart TD`를 사용한다.
- 노드 ID는 ASCII 영문자와 숫자만 사용한다.
- 한글 노드 텍스트는 반드시 큰따옴표로 감싼다.
- 권장 형식:

```text
flowchart TD
    A["사용자 요청"]
    B["입력 검증"]
    A --> B
```

- 소문자 `end`를 노드 ID나 단독 텍스트로 사용하지 않는다.
- 노드 ID가 `o` 또는 `x`로 시작하지 않도록 한다.
- 조건 분기는 마름모 노드를 사용한다.

```text
flowchart TD
    A["요청 수신"] --> B{"인증 성공?"}
    B -->|예| C["업무 처리"]
    B -->|아니오| D["오류 반환"]
```

## Sequence Diagram 규칙

- API 호출, 사용자-서버-DB 흐름은 `sequenceDiagram`을 우선 사용한다.
- 참가자는 영문 alias를 사용하고, 표시 이름은 `as`로 지정한다.
- 권장 형식:

```text
sequenceDiagram
    participant User as 사용자
    participant API as FastAPI
    participant Agent as 에이전트
    User->>API: 분석 요청
    API->>Agent: Mermaid 생성 요청
    Agent-->>API: Mermaid 코드 반환
    API-->>User: 응답 반환
```

- 조건 분기는 `alt`, `else`, `end`만 사용한다.
- 반복은 `loop`, 선택 흐름은 `opt`를 사용한다.
- 복잡한 activation 표기는 MVP에서는 사용하지 않는다.

## 금지 출력

아래 형식은 백엔드 최종 응답의 `mermaid_code`에 포함하지 않는다.

````text
```mermaid
flowchart TD
    A --> B
```
````

```text
아래는 Mermaid 코드입니다:
flowchart TD
    A --> B
```

## Fallback 템플릿

Mermaid 생성에 실패하면 아래 flowchart를 반환한다.

```text
flowchart TD
    A["요청 수신"] --> B["다이어그램 생성 실패"]
    B --> C["입력 또는 서버 로그 확인 필요"]
```

## 프론트엔드 설정

`index.html`은 Mermaid 11 CDN과 아래 설정을 사용한다.

```javascript
mermaid.initialize({
  startOnLoad: false,
  theme: 'neutral',
  securityLevel: 'strict'
});
```
