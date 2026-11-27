---
name: coupling-angular
description: Angular 결합도 패턴. Input/Output이 3개 이상 계층을 통과하거나, 하나의 Service가 5개 이상 값을 관리하거나, A 수정 시 관련 없는 B가 깨질 때
---

# 결합도 (Angular)

코드 변경의 영향 범위를 최소화한다. 한 기능 변경이 다른 기능을 깨뜨리면 안 된다.

## 핵심 패턴

### Input/Output Drilling 제거 (조합 패턴)

❌ Input/Output이 계층을 통과:
```angular-ts
@Component({
  selector: 'item-edit-modal',
  template: `
    <modal>
      <item-edit-body
        [items]="items()" [keyword]="keyword()"
        (keywordChange)="keyword.set($event)"
        [recommendedItems]="recommendedItems()"
        (confirm)="confirm.emit($event)" (close)="close.emit()"
      />
    </modal>
  `
})
export class ItemEditModal {
  items = input.required<Item[]>();
  recommendedItems = input.required<Item[]>();
  confirm = output<Item>();
  close = output<void>();
  protected keyword = signal('');
}

@Component({
  selector: 'item-edit-body',
  template: `
    <input [value]="keyword()" (input)="keywordChange.emit($any($event.target).value)" />
    <button (click)="close.emit()">닫기</button>
    <item-edit-list [keyword]="keyword()" [items]="items()"
      [recommendedItems]="recommendedItems()" (confirm)="confirm.emit($event)" />
  `
})
export class ItemEditBody {
  keyword = input.required<string>();
  keywordChange = output<string>();
  items = input.required<Item[]>();
  recommendedItems = input.required<Item[]>();
  confirm = output<Item>();
  close = output<void>();
}
```

✅ `<ng-content>`로 조합:
```angular-ts
@Component({
  selector: 'item-edit-modal',
  template: `
    <modal [open]="open()" (close)="close.emit()">
      <item-edit-body [keyword]="keyword()" (keywordChange)="keyword.set($event)" (close)="close.emit()">
        <item-edit-list [keyword]="keyword()" [items]="items()"
          [recommendedItems]="recommendedItems()" (confirm)="confirm.emit($event)" />
      </item-edit-body>
    </modal>
  `
})
export class ItemEditModal { /* ... */ }

@Component({
  selector: 'item-edit-body',
  template: `
    <input [value]="keyword()" (input)="keywordChange.emit($any($event.target).value)" />
    <button (click)="close.emit()">닫기</button>
    <ng-content />
  `
})
export class ItemEditBody {
  keyword = input.required<string>();
  keywordChange = output<string>();
  close = output<void>();
}
```

✅ 컴포넌트 단위 DI (providers)로 공유 — 깊은 계층에서:
```angular-ts
@Injectable()
export class ItemEditModalService {
  items = signal<Item[]>([]);
  recommendedItems = signal<Item[]>([]);
}

@Component({
  selector: 'item-edit-modal',
  providers: [ItemEditModalService],
  template: `...`
})
export class ItemEditModal { /* items, recommendedItems를 service에 set */ }
```

### 책임 분리

❌ 모든 것을 관리하는 Service:
```angular-ts
@Injectable({ providedIn: 'root' })
export class PageStateService {
  route = inject(ActivatedRoute);
  router = inject(Router);
  queryParams = toSignal(this.route.queryParams);

  values = computed(() => {
    const params = this.queryParams() ?? {};
    return {
      cardId: params['cardId'] ? Number(params['cardId']) : undefined,
      statementId: params['statementId'] ? Number(params['statementId']) : undefined,
      dateFrom: params['dateFrom'] ? moment(params['dateFrom']) : moment().subtract(3, 'month'),
      dateTo: params['dateTo'] ? moment(params['dateTo']) : moment(),
      statusList: params['statusList'] as StatementStatusType[] | undefined,
    };
  });

  setCardId(cardId: number) { /* ... */ }
  setStatementId(statementId: number) { /* ... */ }
  setDateFrom(date?: Moment) { /* ... */ }
  // ...
}
```

✅ 단일 책임 Service:
```angular-ts
@Injectable({ providedIn: 'root' })
export class CardIdQueryParamService {
  route = inject(ActivatedRoute);
  router = inject(Router);
  queryParams = toSignal(this.route.queryParams);

  value = computed(() => {
    const params = this.queryParams() ?? {};
    return params['cardId'] ? Number(params['cardId']) : undefined;
  });

  set(cardId: number) {
    this.router.navigate([], { queryParams: { cardId }, queryParamsHandling: 'merge' });
  }
}
```

## 빠른 참조

| 코드 냄새 | 개선 방법 |
|----------|----------|
| 3개 이상 계층 통과하는 Input/Output | `<ng-content>` 조합 |
| 5개 이상 관리하는 Service | 단일 책임 Service로 분리 |
| A 수정 시 관련 없는 B 깨짐 | 결합 지점 식별 후 인터페이스 도입 |
| 모든 곳에서 import하는 util | 사용처 가까이로 이동 |
| Input/Output이 계층을 관통 | `<ng-content>` 조합 또는 컴포넌트 단위 DI (`providers`) |
| 모든 쿼리 파라미터를 한 Service에서 관리 | 쿼리 파라미터별 단일 책임 Service 분리 |

## DI가 적절한 경우

진정한 전역 관심사만: 테마, 로케일, 인증 상태, 10개 이상 컴포넌트가 필요한 데이터.

`providedIn: 'root'` 남용 대신, 컴포넌트 `providers`로 범위 제한 고려.

## 예외: 중복이 나은 경우

- 페이지마다 동작이 달라질 여지가 있을 때
- 공통 코드 수정 시 모든 의존 코드 테스트 부담이 클 때

참고: https://frontend-fundamentals.com/code-quality/loosely-coupled/
