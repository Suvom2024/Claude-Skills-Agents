# Verilog 常见错误参考

按症状分类，方便根据遇到的问题快速定位原因和修复方法。

---

## 1. Latch 推断

**症状**：综合警告 "inferred latch for signal XXX"

### 1.1 不完整的 if（缺少 else）

```verilog
// 错误：缺少 else → latch
always @(*) begin
    if (sel)
        out = a;
    // sel 为 0 时 out 保持 → latch
end

// 正确
always @(*) begin
    if (sel)
        out = a;
    else
        out = b;
end
```

### 1.2 不完整的 case（缺少 default）

```verilog
// 错误：缺少 default → latch
always @(*) begin
    case (state)
        2'd0: out = a;
        2'd1: out = b;
        // 2'd2 和 2'd3 未覆盖 → latch
    endcase
end

// 正确
always @(*) begin
    case (state)
        2'd0:    out = a;
        2'd1:    out = b;
        default: out = {WIDTH{1'b0}};
    endcase
end
```

### 1.3 组合块中信号未在所有分支赋值

```verilog
// 错误：data_valid 在 else 分支未赋值 → latch
always @(*) begin
    if (en) begin
        data_out   = data_in;
        data_valid = 1'b1;
    end else begin
        data_out   = {WIDTH{1'b0}};
        // data_valid 遗漏
    end
end

// 正确：在块开头给所有输出赋默认值
always @(*) begin
    data_out   = {WIDTH{1'b0}};
    data_valid = 1'b0;
    if (en) begin
        data_out   = data_in;
        data_valid = 1'b1;
    end
end
```

**最佳实践**：组合 always 块开头先给所有输出信号赋默认值，然后再用条件覆盖。

---

## 2. 仿真/综合不一致

### 2.1 手动敏感列表遗漏信号

```verilog
// 错误：遗漏 b → 仿真中 b 变化不触发更新，综合后是正确的
always @(a) begin  // 应该是 @(a or b)
    out = a & b;
end

// 正确：使用 @(*)
always @(*) begin
    out = a & b;
end
```

**规则**：组合逻辑永远使用 `always @(*)`，不要手动列信号。

### 2.2 时钟块中使用阻塞赋值

```verilog
// 错误：阻塞赋值在时钟块中 → 仿真竞争条件
always @(posedge clk) begin
    a = b;     // a 立即更新
    c = a;     // c 拿到的是 b（新值），不是预期的旧 a
end

// 正确：非阻塞赋值
always @(posedge clk) begin
    a <= b;    // 所有 RHS 同时采样
    c <= a;    // c 拿到的是 a 的旧值
end
```

### 2.3 组合块中使用非阻塞赋值

```verilog
// 错误：非阻塞赋值在组合块中 → 可能引起仿真意外行为
always @(*) begin
    out <= a + b;  // 不会立即更新
end

// 正确
always @(*) begin
    out = a + b;
end
```

---

## 3. 时序和逻辑 Bug

### 3.1 计数器 Off-by-One

```verilog
// 错误：计数 0~9 共 10 个数，但比较了 10
if (count == 4'd10) begin  // count 到 10 才回绕 → 实际计了 11 个
    count <= 4'd0;
end

// 正确
if (count == 4'd9) begin   // count 到 9 回绕 → 计 0~9 共 10 个
    count <= 4'd0;
end
```

### 3.2 FSM 死状态

```verilog
// 错误：S_ERROR 状态无出口 → 进入后永远卡死
S_ERROR: begin
    error_flag = 1'b1;
    // 没有跳转条件
end

// 正确：所有状态都必须有跳转出口或明确的保持逻辑
S_ERROR: begin
    error_flag = 1'b1;
    state_next = S_IDLE;  // 下一拍回到 IDLE
end
```

### 3.3 流水线气泡 / Valid 不同步

```verilog
// 错误：数据流水了 3 级，valid 只流水了 2 级
data_p1 <= data_in;     valid_p1 <= valid_in;
data_p2 <= data_p1;     valid_p2 <= valid_p1;
data_p3 <= data_p2;     // valid_p3 遗漏！

// 正确：数据和 valid 始终同步
data_p1 <= data_in;     valid_p1 <= valid_in;
data_p2 <= data_p1;     valid_p2 <= valid_p1;
data_p3 <= data_p2;     valid_p3 <= valid_p2;
```

### 3.4 注册输出被忽略的 1 周期延迟

```verilog
// 注意：注册输出有 1 拍延迟
// 如果上游在 valid 的同一拍就期望读到数据，需要用组合输出
always @(posedge clk) begin
    rd_data <= mem[rd_addr];  // 数据在下一个时钟周期才可用
end
```

---

## 4. 位宽不匹配

### 4.1 无宽度字面量

```verilog
// 错误：1 是 32 位整数，与 8 位 count 相加会有隐式截断
reg [7:0] count;
count <= count + 1;      // 32 位加法，结果截断到 8 位

// 正确
count <= count + 1'b1;   // 8 位加法
count <= count + 8'd1;   // 也可以
```

### 4.2 拼接宽度不匹配

```verilog
// 错误：拼接的总宽度不等于目标
reg [15:0] result;
result = {a, b};  // 如果 a 是 6 位，b 是 8 位 → 14 位，高 2 位不确定

// 正确：确保拼接宽度匹配，或显式补位
result = {2'b0, a, b};
```

### 4.3 符号扩展问题

```verilog
// 注意：Verilog 默认无符号运算
reg signed [7:0] a = -8'd5;
reg [15:0] b;
b = a;  // 无符号扩展 → b = 16'h00FB (251), 不是 -5

// 正确：使用 $signed 或手动符号扩展
b = {{8{a[7]}}, a};  // 手动符号扩展
```

---

## 5. 复位问题

### 5.1 寄存器漏复位

```verilog
// 错误：data_buf 没有复位值
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        state <= S_IDLE;
        count <= 8'd0;
        // data_buf 遗漏！上电后值不确定
    end else begin
        // ...
        data_buf <= data_in;
    end
end

// 正确：复位分支列出所有寄存器
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        state    <= S_IDLE;
        count    <= 8'd0;
        data_buf <= {DATA_WIDTH{1'b0}};
    end else begin
        // ...
    end
end
```

### 5.2 异步复位不在敏感列表中

```verilog
// 错误：rst_n 不在敏感列表 → 综合器不知道是异步复位
always @(posedge clk) begin        // 应该是 @(posedge clk or negedge rst_n)
    if (!rst_n)
        state <= S_IDLE;
    else
        state <= state_next;
end

// 正确
always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        state <= S_IDLE;
    else
        state <= state_next;
end
```

### 5.3 复位极性不一致

```verilog
// 错误：有的模块用 rst_n (active-low)，有的用 rst (active-high)
// 接口混乱导致复位失效

// 正确：全项目统一用 active-low rst_n
```

---

## 6. 多驱动

```verilog
// 错误：data_out 在两个 always 块中赋值 → 多驱动
always @(posedge clk) begin
    if (mode_a)
        data_out <= a_data;
end

always @(posedge clk) begin
    if (mode_b)
        data_out <= b_data;  // 冲突！
end

// 正确：合并到一个 always 块
always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        data_out <= {WIDTH{1'b0}};
    else if (mode_a)
        data_out <= a_data;
    else if (mode_b)
        data_out <= b_data;
    else
        data_out <= data_out;
end
```
