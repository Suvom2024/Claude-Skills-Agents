---
name: predictability-angular
description: Angular 예측 가능성 패턴. Service 메서드에 tap()으로 숨은 부수 효과, Observable/Signal 반환 타입 혼용
---

# 예측 가능성 (Angular)

함수는 이름이 암시하는 대로 동작해야 한다. 숨겨진 동작이 없어야 한다.

## 핵심 패턴

### 숨은 로직 드러내기

❌ Service 메서드에 `tap()`으로 숨은 부수 효과:
```angular-ts
@Injectable({ providedIn: 'root' })
export class BalanceService {
  private http = inject(HttpClient);

  fetchBalance(): Observable<number> {
    return this.http.get<number>('...').pipe(
      tap(() => logging.log('balance_fetched')) // 숨은 부수 효과!
    );
  }
}
```

✅ Service는 순수하게, 부수 효과는 호출부에서:
```angular-ts
@Injectable({ providedIn: 'root' })
export class BalanceService {
  private http = inject(HttpClient);

  fetchBalance(): Observable<number> {
    return this.http.get<number>('...');
  }
}

// 호출부에서 명시적으로
this.balanceService.fetchBalance().pipe(
  tap(() => logging.log('balance_fetched'))
).subscribe();
```

❌ 바텀시트 열기 Service에 로깅, 닫기 등 여러 부수 효과가 숨어 있음:
```angular-ts
@Injectable({ providedIn: 'root' })
export class OpenMaintenanceBottomSheetService {
  open(info: TelecomMaintenanceInfo): Observable<boolean> {
    this.logger.log('점검 바텀시트 열림');
    return this.maintenanceBottomSheet.open(info).pipe(
      tap(result => { if (result) this.logger.log('알림받기 클릭'); }),
      tap(() => this.closeView())
    );
  }
}
```

✅ 이름으로 예측 가능하도록 분리하거나 이름 변경.

### 반환 타입 통일

❌ 같은 종류의 Service 메서드인데 반환 타입이 다름:
```angular-ts
@Injectable({ providedIn: 'root' })
export class UserService {
  getUser(): Observable<User> {
    return this.http.get<User>('/api/user');
  }
  getServerTime(): Signal<Date | undefined> {
    return toSignal(this.http.get<{ time: string }>('/api/server-time').pipe(
      map(res => new Date(res.time))
    ));
  }
}
```

✅ 반환 타입 통일 (`Observable` 또는 `Signal` 중 하나로):
```angular-ts
@Injectable({ providedIn: 'root' })
export class UserService {
  getUser(): Observable<User> {
    return this.http.get<User>('/api/user');
  }
  getServerTime(): Observable<Date> {
    return this.http.get<{ time: string }>('/api/server-time').pipe(
      map(res => new Date(res.time))
    );
  }
}
```

❌ 같은 종류인데 반환 타입 다름 (공통):
```ts
function checkIsNameValid(name: string) {
  return name.length > 0; // boolean
}
function checkIsAgeValid(age: number) {
  if (age < 18) return { ok: false, reason: "18세 이상" };
  return { ok: true }; // 객체
}
```

✅ Discriminated Union으로 통일:
```ts
type ValidationResult = { ok: true } | { ok: false; reason: string };

function checkIsNameValid(name: string): ValidationResult {
  if (name.length === 0) return { ok: false, reason: "이름 필수" };
  return { ok: true };
}
```

## 빠른 참조

| 코드 냄새 | 개선 방법 |
|----------|----------|
| `getX()`에 부수 효과 | 순수 getter와 action 분리 |
| `calculateX()`가 저장함 | `calculateAndSaveX()`로 이름 변경 또는 분리 |
| 같은 종류인데 반환 타입 다름 | Discriminated Union: `{ ok: true } \| { ok: false; reason }` |
| Service 메서드 내 `tap()`에 숨은 로깅/네비게이션 | 순수 Service + 호출부에서 명시적 파이프 |
| 같은 Service에서 `Observable`과 `Signal` 혼용 | 하나의 반환 타입으로 통일 |

## 주의사항

- 부수 효과를 제거하지 말고 명시적 위치로 이동
- 지나치게 복잡한 타입 피하기
- 기존 API 계약 유지

참고: https://frontend-fundamentals.com/code-quality/predictable/
