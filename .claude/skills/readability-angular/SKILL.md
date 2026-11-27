---
name: readability-angular
description: Angular 가독성 패턴. @if/@else 분기 혼재, 복잡한 조건식, 동시에 실행되지 않는 코드가 한 컴포넌트에 섞여 있을 때
---

# 가독성 (Angular)

코드는 읽기 쉬워야 한다. 읽는 사람이 코드 의도를 빠르게 파악할 수 있어야 한다.

## 핵심 패턴

### 동시에 실행되지 않는 코드 분리

❌ viewer/admin 로직이 한 컴포넌트에 섞임:
```angular-ts
@Component({
  selector: 'submit-button',
  template: `
    @if (isViewer()) {
      <text-button [disabled]="true">Submit</text-button>
    } @else {
      <button type="submit">Submit</button>
    }
  `
})
export class SubmitButton {
  roleService = inject(RoleService);
  isViewer = computed(() => this.roleService.role() === 'viewer');

  constructor() {
    effect(() => {
      if (this.isViewer()) return;
      showButtonAnimation();
    });
  }
}
```

✅ 분기별로 분리:
```angular-ts
@Component({
  selector: 'submit-button',
  template: `
    @if (isViewer()) {
      <viewer-submit-button />
    } @else {
      <admin-submit-button />
    }
  `
})
export class SubmitButton {
  roleService = inject(RoleService);
  isViewer = computed(() => this.roleService.role() === 'viewer');
}

@Component({ selector: 'viewer-submit-button', template: `<text-button [disabled]="true">Submit</text-button>` })
export class ViewerSubmitButton {}

@Component({ selector: 'admin-submit-button', template: `<button type="submit">Submit</button>` })
export class AdminSubmitButton {
  constructor() { effect(() => { showButtonAnimation(); }); }
}
```

### 구현 상세 추상화하기

❌ 인증 확인/리다이렉트 로직이 컴포넌트에 그대로 노출:
```angular-ts
@Component({ selector: 'login-start-page', template: `<!-- 로그인 관련 -->` })
export class LoginStartPage {
  authService = inject(AuthService);
  constructor() {
    this.authService.checkLogin().subscribe(status => {
      if (status === 'LOGGED_IN') { location.href = "/home"; }
    });
  }
}
```

✅ Route Guard로 추상화:
```angular-ts
const authGuard: CanActivateFn = () => {
  const authService = inject(AuthService);
  const router = inject(Router);
  return authService.checkLoginStatus().pipe(
    map(status => status === 'LOGGED_IN' ? router.parseUrl('/home') : true)
  );
};
```

### 복잡한 조건에 이름 붙이기

❌ 조건이 무슨 뜻인지 바로 안 보임:
```ts
if (user.age >= 18 && !user.isBanned && user.emailVerified) { ... }
```

✅ 의도를 이름으로 표현:
```ts
const canPurchase = user.age >= 18 && !user.isBanned && user.emailVerified;
if (canPurchase) { ... }
```

### 시점 이동 줄이기

❌ 정책 데이터와 사용 지점이 멀어 위아래로 왔다갔다:
```ts
const POLICY_SET = { admin: ['invite', 'view'], viewer: ['view'] };
// ... 많은 코드 ...
if (POLICY_SET[user.role].includes('invite')) { ... }
```

✅ 조건을 한눈에 볼 수 있는 구조로 관리:
```angular-ts
@Component({
  template: `
    <button [disabled]="!policy().canInvite">Invite</button>
    <button [disabled]="!policy().canView">View</button>
  `
})
export class Page {
  policy = computed(() => ({ canInvite: this.role() === 'admin', canView: true }));
}
```

## 빠른 참조

| 코드 냄새 | 개선 방법 |
|----------|----------|
| 중첩된 삼항 연산자 | `if`문이나 early return 사용 |
| 복잡한 조건 `a && !b \|\| c` | 의미있는 이름 붙이기: `const canProceed = ...` |
| 여러 분기가 교차됨 | 분기별로 별도 컴포넌트 분리 |
| 코드 위아래로 왔다갔다 | 조건을 한눈에 볼 수 있는 객체로 관리 |
| 인증/리다이렉트 로직이 컴포넌트에 노출 | Route Guard (`CanActivateFn`)로 추상화 |

## 주의사항

- 간단한 로직까지 과도하게 추상화하지 말 것
- 나쁜 코드에 주석 대신 코드 자체를 개선
- "미래 유연성" 위해 깊은 계층 만들지 말 것

참고: https://frontend-fundamentals.com/code-quality/readable/
