# Verilog 设计模式参考

每个模式包含：用途说明、模板代码、常见陷阱。
按需查阅对应章节，不需要全部阅读。

---

## 目录

1. [Mealy/Moore FSM（三段式）](#1-mealymoore-fsm三段式)
2. [同步 FIFO](#2-同步-fifo)
3. [N 级 Pipeline](#3-n-级-pipeline)
4. [Valid/Ready Handshake + Skid Buffer](#4-validready-handshake--skid-buffer)
5. [Round-Robin Arbiter](#5-round-robin-arbiter)
6. [Fixed-Priority Arbiter](#6-fixed-priority-arbiter)
7. [参数化 Counter](#7-参数化-counter)
8. [Shift Register](#8-shift-register)
9. [Edge Detector](#9-edge-detector)
10. [Debouncer](#10-debouncer)
11. [Clock Divider](#11-clock-divider)
12. [Dual-Port RAM](#12-dual-port-ram)
13. [2-FF Synchronizer (CDC)](#13-2-ff-synchronizer-cdc)

---

## 1. Mealy/Moore FSM（三段式）

**用途**：任何需要状态控制的序列逻辑。三段式（状态寄存器 + 次态组合逻辑 + 输出组合逻辑）最不容易出错。

```verilog
module fsm_example #(
    parameter DATA_WIDTH = 8
) (
    input  wire clk,
    input  wire rst_n,
    input  wire start,
    input  wire done_cond,
    output reg  busy,
    output reg  result_valid
);

// ── State encoding ────────────────────────────
localparam [1:0] S_IDLE = 2'd0,
                 S_LOAD = 2'd1,
                 S_PROC = 2'd2,
                 S_DONE = 2'd3;

reg [1:0] state, state_next;

// ── 第一段：状态寄存器 ────────────────────────
always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        state <= S_IDLE;
    else
        state <= state_next;
end

// ── 第二段：次态组合逻辑 ──────────────────────
always @(*) begin
    state_next = state;  // 默认保持当前状态（防 latch）
    case (state)
        S_IDLE: begin
            if (start)
                state_next = S_LOAD;
            else
                state_next = S_IDLE;
        end
        S_LOAD: begin
            state_next = S_PROC;
        end
        S_PROC: begin
            if (done_cond)
                state_next = S_DONE;
            else
                state_next = S_PROC;
        end
        S_DONE: begin
            state_next = S_IDLE;
        end
        default: state_next = S_IDLE;  // 安全回退
    endcase
end

// ── 第三段：输出组合逻辑（Moore 输出） ────────
always @(*) begin
    busy         = 1'b0;
    result_valid = 1'b0;
    case (state)
        S_IDLE: begin
            busy         = 1'b0;
            result_valid = 1'b0;
        end
        S_LOAD: begin
            busy         = 1'b1;
            result_valid = 1'b0;
        end
        S_PROC: begin
            busy         = 1'b1;
            result_valid = 1'b0;
        end
        S_DONE: begin
            busy         = 1'b0;
            result_valid = 1'b1;
        end
        default: begin
            busy         = 1'b0;
            result_valid = 1'b0;
        end
    endcase
end

endmodule
```

**常见陷阱**：
- 次态逻辑的 case 没写 default → 推断 latch
- 忘记在 case 开头给 `state_next` 赋默认值
- Mealy 输出（依赖输入）时，输出的组合逻辑需要额外判断输入信号，注意不要漏分支
- 状态编码改了但没更新位宽声明

---

## 2. 同步 FIFO

**用途**：同一时钟域内的数据缓冲，解耦生产者和消费者。

```verilog
module sync_fifo #(
    parameter DATA_WIDTH = 8,
    parameter DEPTH      = 16,
    parameter ADDR_WIDTH = $clog2(DEPTH)
) (
    input  wire                    clk,
    input  wire                    rst_n,
    // Write port
    input  wire                    wr_en,
    input  wire [DATA_WIDTH-1:0]   wr_data,
    // Read port
    input  wire                    rd_en,
    output reg  [DATA_WIDTH-1:0]   rd_data,
    // Status
    output wire                    full,
    output wire                    empty,
    output reg  [ADDR_WIDTH:0]     count     // 当前存储量
);

// ── Memory ────────────────────────────────────
reg [DATA_WIDTH-1:0] mem [0:DEPTH-1];

// ── Pointers ──────────────────────────────────
reg [ADDR_WIDTH-1:0] wr_ptr;
reg [ADDR_WIDTH-1:0] rd_ptr;

// ── Status flags ──────────────────────────────
assign full  = (count == DEPTH[ADDR_WIDTH:0]);
assign empty = (count == {(ADDR_WIDTH+1){1'b0}});

// ── Write logic ───────────────────────────────
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        wr_ptr <= {ADDR_WIDTH{1'b0}};
    end else if (wr_en && !full) begin
        mem[wr_ptr] <= wr_data;
        if (wr_ptr == DEPTH[ADDR_WIDTH-1:0] - 1'b1)
            wr_ptr <= {ADDR_WIDTH{1'b0}};
        else
            wr_ptr <= wr_ptr + 1'b1;
    end
end

// ── Read logic ────────────────────────────────
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        rd_ptr  <= {ADDR_WIDTH{1'b0}};
        rd_data <= {DATA_WIDTH{1'b0}};
    end else if (rd_en && !empty) begin
        rd_data <= mem[rd_ptr];
        if (rd_ptr == DEPTH[ADDR_WIDTH-1:0] - 1'b1)
            rd_ptr <= {ADDR_WIDTH{1'b0}};
        else
            rd_ptr <= rd_ptr + 1'b1;
    end
end

// ── Count logic ───────────────────────────────
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        count <= {(ADDR_WIDTH+1){1'b0}};
    end else begin
        case ({wr_en && !full, rd_en && !empty})
            2'b10:   count <= count + 1'b1;
            2'b01:   count <= count - 1'b1;
            default: count <= count;  // 同时读写或无操作
        endcase
    end
end

endmodule
```

**常见陷阱**：
- 指针 wrap-around 比较的是 `DEPTH-1` 不是 `DEPTH`
- count 的位宽需要比地址宽 1 位，才能表示 `DEPTH` 这个值
- 同时读写时 count 不变，但指针都要递增
- 读出数据有 1 周期延迟（注册输出），如果需要 0 延迟用组合读

---

## 3. N 级 Pipeline

**用途**：提高吞吐量，拆分关键路径。关键是数据和 valid 必须同步流水。

```verilog
module pipeline #(
    parameter DATA_WIDTH = 8,
    parameter STAGES     = 3
) (
    input  wire                    clk,
    input  wire                    rst_n,
    input  wire [DATA_WIDTH-1:0]   data_in,
    input  wire                    valid_in,
    output wire [DATA_WIDTH-1:0]   data_out,
    output wire                    valid_out
);

// ── Pipeline registers ────────────────────────
reg [DATA_WIDTH-1:0] data_pipe [0:STAGES-1];
reg                  valid_pipe[0:STAGES-1];

integer i;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        for (i = 0; i < STAGES; i = i + 1) begin
            data_pipe[i]  <= {DATA_WIDTH{1'b0}};
            valid_pipe[i] <= 1'b0;
        end
    end else begin
        // 第一级
        data_pipe[0]  <= data_in;
        valid_pipe[0] <= valid_in;
        // 后续级
        for (i = 1; i < STAGES; i = i + 1) begin
            data_pipe[i]  <= data_pipe[i-1];
            valid_pipe[i] <= valid_pipe[i-1];
        end
    end
end

assign data_out  = data_pipe[STAGES-1];
assign valid_out = valid_pipe[STAGES-1];

endmodule
```

**带反压（backpressure）的流水线**：
```verilog
// stall 信号冻结整条流水线
always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        // ... 复位
    end else if (!stall) begin
        data_pipe[0]  <= data_in;
        valid_pipe[0] <= valid_in;
        for (i = 1; i < STAGES; i = i + 1) begin
            data_pipe[i]  <= data_pipe[i-1];
            valid_pipe[i] <= valid_pipe[i-1];
        end
    end
    // stall 时所有寄存器保持不变
end
```

**常见陷阱**：
- valid 没有和数据一起流水 → 输出时序错位
- 反压时只冻结了数据没冻结 valid → 产生虚假 valid
- 流水线级数改了但忘记更新相关模块中的延迟补偿

---

## 4. Valid/Ready Handshake + Skid Buffer

**用途**：模块间数据传输的标准接口。

**握手规则**：
- `valid` 不依赖 `ready`（发送端独立决定何时发数据）
- `valid` 拉高后，在 `ready` 为低期间不可撤回
- `valid` 为高期间数据保持稳定
- 传输完成条件：`valid && ready` 同时为高

**Skid Buffer（打破组合路径）**：

```verilog
module skid_buffer #(
    parameter DATA_WIDTH = 8
) (
    input  wire                    clk,
    input  wire                    rst_n,
    // Upstream (input)
    input  wire [DATA_WIDTH-1:0]   s_data,
    input  wire                    s_valid,
    output wire                    s_ready,
    // Downstream (output)
    output reg  [DATA_WIDTH-1:0]   m_data,
    output reg                     m_valid,
    input  wire                    m_ready
);

reg [DATA_WIDTH-1:0] buf_data;
reg                  buf_valid;

// 上游 ready：当 buffer 为空时可以接收
assign s_ready = !buf_valid;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        m_data    <= {DATA_WIDTH{1'b0}};
        m_valid   <= 1'b0;
        buf_data  <= {DATA_WIDTH{1'b0}};
        buf_valid <= 1'b0;
    end else begin
        // 下游接收了数据
        if (m_valid && m_ready) begin
            if (buf_valid) begin
                // buffer 有数据，送出 buffer
                m_data    <= buf_data;
                m_valid   <= 1'b1;
                buf_valid <= 1'b0;
            end else if (s_valid) begin
                // buffer 空，直接转发上游
                m_data  <= s_data;
                m_valid <= 1'b1;
            end else begin
                m_valid <= 1'b0;
            end
        end else if (!m_valid) begin
            // 下游空闲，直接接受上游
            if (s_valid) begin
                m_data  <= s_data;
                m_valid <= 1'b1;
            end
        end else begin
            // 下游阻塞 (m_valid && !m_ready)
            if (s_valid && s_ready) begin
                buf_data  <= s_data;
                buf_valid <= 1'b1;
            end
        end
    end
end

endmodule
```

**常见陷阱**：
- valid 依赖了 ready → 产生组合环路
- 数据在 valid 为高期间改变 → 下游采到错误数据
- 忘记处理 buffer 满时的上游阻塞

---

## 5. Round-Robin Arbiter

**用途**：公平地在多个请求者间分配资源。

```verilog
module rr_arbiter #(
    parameter N = 4  // 请求者数量
) (
    input  wire         clk,
    input  wire         rst_n,
    input  wire [N-1:0] req,    // 请求信号
    output reg  [N-1:0] grant   // 授权信号（one-hot）
);

reg [$clog2(N)-1:0] last_grant;  // 上次授权的编号
reg [N-1:0]         mask_req;
reg [$clog2(N)-1:0] next_grant;
reg                  found;

integer i;

// ── 组合：基于 last_grant 的旋转优先级 ───────
always @(*) begin
    found      = 1'b0;
    next_grant = last_grant;
    grant      = {N{1'b0}};
    // 从 last_grant+1 开始扫描，找到第一个有效请求
    for (i = 0; i < N; i = i + 1) begin
        if (!found) begin
            // 旋转索引
            if (req[(last_grant + 1 + i) % N]) begin
                next_grant = (last_grant + 1 + i) % N;
                found      = 1'b1;
            end
        end
    end
    if (found)
        grant[next_grant] = 1'b1;
end

// ── 时序：更新 last_grant ─────────────────────
always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        last_grant <= {$clog2(N){1'b0}};
    else if (|grant)
        last_grant <= next_grant;
end

endmodule
```

**常见陷阱**：
- 取模运算 `%` 对非 2 的幂可能不可综合，可改用双倍展开扫描
- `for` 循环中的 `found` 标志确保只选一个获胜者
- 无请求时 `grant` 应全 0

---

## 6. Fixed-Priority Arbiter

**用途**：简单的固定优先级仲裁，低编号优先。

```verilog
module fixed_arbiter #(
    parameter N = 4
) (
    input  wire [N-1:0] req,
    output reg  [N-1:0] grant
);

integer i;
reg found;

always @(*) begin
    grant = {N{1'b0}};
    found = 1'b0;
    for (i = 0; i < N; i = i + 1) begin
        if (!found && req[i]) begin
            grant[i] = 1'b1;
            found    = 1'b1;
        end
    end
end

endmodule
```

---

## 7. 参数化 Counter

**用途**：各种可配置的计数器。

```verilog
module counter #(
    parameter WIDTH     = 8,
    parameter MAX_COUNT = 255   // 计数到 MAX_COUNT-1 后回绕
) (
    input  wire             clk,
    input  wire             rst_n,
    input  wire             en,       // 计数使能
    input  wire             load,     // 同步加载
    input  wire [WIDTH-1:0] load_val, // 加载值
    output reg  [WIDTH-1:0] count,
    output wire             wrap      // 回绕脉冲
);

assign wrap = en && (count == MAX_COUNT[WIDTH-1:0] - 1'b1);

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        count <= {WIDTH{1'b0}};
    end else if (load) begin
        count <= load_val;
    end else if (en) begin
        if (count == MAX_COUNT[WIDTH-1:0] - 1'b1)
            count <= {WIDTH{1'b0}};
        else
            count <= count + 1'b1;
    end
end

endmodule
```

**常见陷阱**：
- 比较 `MAX_COUNT` 而不是 `MAX_COUNT - 1` → off-by-one
- `wrap` 信号需要在 en 有效时才产生
- 加载优先级高于计数

---

## 8. Shift Register

**用途**：串并转换、延迟线、移位操作。

```verilog
// 串入并出 (SIPO)
module sipo_shift #(
    parameter WIDTH = 8
) (
    input  wire             clk,
    input  wire             rst_n,
    input  wire             shift_en,
    input  wire             serial_in,
    output wire [WIDTH-1:0] parallel_out,
    output reg              done       // WIDTH 个位接收完成
);

reg [WIDTH-1:0]        shift_reg;
reg [$clog2(WIDTH)-1:0] bit_count;

assign parallel_out = shift_reg;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        shift_reg <= {WIDTH{1'b0}};
        bit_count <= {$clog2(WIDTH){1'b0}};
        done      <= 1'b0;
    end else if (shift_en) begin
        shift_reg <= {shift_reg[WIDTH-2:0], serial_in};  // MSB first
        if (bit_count == WIDTH[$clog2(WIDTH)-1:0] - 1'b1) begin
            bit_count <= {$clog2(WIDTH){1'b0}};
            done      <= 1'b1;
        end else begin
            bit_count <= bit_count + 1'b1;
            done      <= 1'b0;
        end
    end else begin
        done <= 1'b0;
    end
end

endmodule
```

---

## 9. Edge Detector

**用途**：检测信号的上升沿、下降沿或双边沿。

```verilog
module edge_detect (
    input  wire clk,
    input  wire rst_n,
    input  wire sig_in,
    output wire rise,    // 上升沿脉冲
    output wire fall,    // 下降沿脉冲
    output wire both     // 任意边沿脉冲
);

reg sig_d;  // 延迟一拍

always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        sig_d <= 1'b0;
    else
        sig_d <= sig_in;
end

assign rise = sig_in & ~sig_d;
assign fall = ~sig_in & sig_d;
assign both = sig_in ^ sig_d;

endmodule
```

**常见陷阱**：
- 如果 `sig_in` 来自其他时钟域，需要先做 2-FF 同步再检测边沿
- 复位后第一个时钟周期可能产生虚假边沿（取决于 `sig_in` 的初始值）

---

## 10. Debouncer

**用途**：消除机械开关的抖动。

```verilog
module debounce #(
    parameter COUNTER_WIDTH = 16  // 去抖计数器位宽
) (
    input  wire clk,
    input  wire rst_n,
    input  wire btn_in,     // 原始按键输入
    output reg  btn_stable  // 去抖后的稳定输出
);

reg [COUNTER_WIDTH-1:0] cnt;
reg                     btn_sync;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        cnt        <= {COUNTER_WIDTH{1'b0}};
        btn_sync   <= 1'b0;
        btn_stable <= 1'b0;
    end else begin
        btn_sync <= btn_in;  // 同步到本时钟域
        if (btn_sync != btn_stable) begin
            // 输入与稳定值不同，开始计数
            if (cnt == {COUNTER_WIDTH{1'b1}}) begin
                btn_stable <= btn_sync;
                cnt        <= {COUNTER_WIDTH{1'b0}};
            end else begin
                cnt <= cnt + 1'b1;
            end
        end else begin
            cnt <= {COUNTER_WIDTH{1'b0}};
        end
    end
end

endmodule
```

---

## 11. Clock Divider

**用途**：生成低频时钟。注意：分频后的时钟最好作为时钟使能而非真正的时钟信号使用。

```verilog
// 偶数分频 (DIV_FACTOR 必须为偶数)
module clk_divider #(
    parameter DIV_FACTOR = 10   // 分频系数（须为偶数）
) (
    input  wire clk,
    input  wire rst_n,
    output reg  clk_en   // 时钟使能脉冲（推荐用法）
);

localparam HALF = DIV_FACTOR / 2;
localparam CNT_WIDTH = $clog2(HALF);

reg [CNT_WIDTH-1:0] cnt;

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        cnt    <= {CNT_WIDTH{1'b0}};
        clk_en <= 1'b0;
    end else begin
        if (cnt == HALF[CNT_WIDTH-1:0] - 1'b1) begin
            cnt    <= {CNT_WIDTH{1'b0}};
            clk_en <= 1'b1;  // 一个周期的脉冲
        end else begin
            cnt    <= cnt + 1'b1;
            clk_en <= 1'b0;
        end
    end
end

endmodule
```

**推荐用法**：下游模块仍用原始 `clk`，在 `clk_en` 为高时执行操作：
```verilog
always @(posedge clk or negedge rst_n) begin
    if (!rst_n)
        data <= 0;
    else if (clk_en)  // 仅在分频使能时更新
        data <= data_next;
end
```

---

## 12. Dual-Port RAM

**用途**：双端口存储，一个端口读、一个端口写（或双读写）。

```verilog
module dual_port_ram #(
    parameter DATA_WIDTH = 8,
    parameter DEPTH      = 256,
    parameter ADDR_WIDTH = $clog2(DEPTH)
) (
    input  wire                    clk,
    // Port A (Write)
    input  wire                    wr_en,
    input  wire [ADDR_WIDTH-1:0]   wr_addr,
    input  wire [DATA_WIDTH-1:0]   wr_data,
    // Port B (Read)
    input  wire [ADDR_WIDTH-1:0]   rd_addr,
    output reg  [DATA_WIDTH-1:0]   rd_data
);

reg [DATA_WIDTH-1:0] mem [0:DEPTH-1];

// ── Write port ────────────────────────────────
always @(posedge clk) begin
    if (wr_en)
        mem[wr_addr] <= wr_data;
end

// ── Read port (registered output, 1-cycle latency) ─
always @(posedge clk) begin
    rd_data <= mem[rd_addr];
end

endmodule
```

**注意**：
- 注册读输出是标准做法，映射到 Block RAM
- 如需写优先（读写同地址时读到新数据），需要旁路逻辑
- 无复位——RAM 内容不需要复位（综合工具会推断 Block RAM）

---

## 13. 2-FF Synchronizer (CDC)

**用途**：跨时钟域传输单 bit 信号。防止亚稳态。

```verilog
module sync_2ff (
    input  wire clk_dst,    // 目标时钟域
    input  wire rst_n,
    input  wire async_in,   // 来自源时钟域的信号
    output wire sync_out    // 同步后的信号
);

reg sync_ff1;
reg sync_ff2;

always @(posedge clk_dst or negedge rst_n) begin
    if (!rst_n) begin
        sync_ff1 <= 1'b0;
        sync_ff2 <= 1'b0;
    end else begin
        sync_ff1 <= async_in;
        sync_ff2 <= sync_ff1;
    end
end

assign sync_out = sync_ff2;

endmodule
```

**常见陷阱**：
- 只能同步单 bit 信号。多 bit 信号（如数据总线）需要使用握手协议或异步 FIFO
- 同步器引入 2 个目标时钟周期的延迟
- 不要在同步器的两个 FF 之间插入组合逻辑
