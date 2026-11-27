---
name: cohesion-angular
description: Angular 응집도 패턴. 한 기능 수정 시 components/services/models 여러 디렉토리를 건드리거나, 폼 검증이 흩어져 있을 때
---

# 응집도 (Angular)

함께 수정되는 코드는 함께 있어야 한다.

## 핵심 패턴

### 함께 수정되는 파일을 같은 디렉토리에 두기

❌ 종류별 분리 (의존 관계 파악 어려움):
```
src/app/
├── components/user-form.component.ts
├── services/user.service.ts
├── models/user.model.ts
└── validators/user.validator.ts
```

✅ 도메인별 배치:
```
src/app/
├── shared/       # 전역 공유
└── domains/user/ # User 관련 코드 모음
    ├── user-form.component.ts
    ├── user.service.ts
    ├── user.model.ts
    └── user.validator.ts
```

### 폼의 응집도 생각하기

❌ 검증이 컴포넌트, Validator, Service에 흩어짐:
```
src/app/
├── components/forms/CreditCardForm.ts
├── validators/payment.validator.ts
└── services/payment-validation.service.ts
```

✅ ReactiveFormsModule로 필드 단위 응집:
```angular-ts
form = this.fb.nonNullable.group({
  name: ['', [nameValidator]],
  email: ['', [emailValidator]]
});

function nameValidator(control: AbstractControl): ValidationErrors | null {
  if (!control.value?.trim()) return { message: '이름을 입력해주세요.' };
  return null;
}
```

✅ 또는 폼 전체 단위 응집:
```angular-ts
form = this.fb.nonNullable.group({
  name: [''], email: ['']
}, { validators: formValidator });
```

### 매직 넘버 제거

같은 숫자가 여러 곳에 있으면 한쪽만 수정되어 버그 발생.

❌ 분산:
```ts
// pagination.component.ts
const pages = Math.ceil(total / 20);
// items.service.ts
const offset = (page - 1) * 20;
```

✅ 상수로 통합:
```ts
export const PAGE_SIZE = 20;
import { PAGE_SIZE } from './constants';
```

## 빠른 참조

| 코드 냄새 | 개선 방법 |
|----------|----------|
| 같은 매직 넘버 3곳 이상 | 공유 상수로 추출 |
| 기능이 `components/`, `services/`, `models/` 모두 수정 | `domains/featureName/`으로 배치 |
| 긴 상대 경로 `../../..` | 파일들을 가까이 배치 |
| 타입 정의가 사용처와 멀리 떨어짐 | 사용하는 코드와 함께 배치 |
| 폼 검증이 여러 파일에 분산 | 필드 단위 또는 폼 전체 단위로 응집 |

## 예외: 중복이 나은 경우

- 두 기능이 다르게 발전할 가능성이 높을 때
- 공유 시 원치 않는 의존성이 생길 때
- 공유 코드가 5줄 미만으로 단순할 때

참고: https://frontend-fundamentals.com/code-quality/cohesive/
