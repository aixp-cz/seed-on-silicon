// Mereni prvni chyby synchronniho obvodu na iCE40UP5K (iCESugar).
// 12 MHz domena: okna, merak kmitoctu, UART. Rychla domena (PLL): mereny obvod.
// Port board/top.v na Tang Primer 20K (GW2A-18): 27 MHz domena, rychla domena z rPLL.
// CLKOUT = 27/(IDIV+1)*(FBDIV+1), VCO = CLKOUT*ODIV (500-1250 MHz), CLKOUT 3.9-625 MHz (gowin_pll).
`ifndef IDIV
`define IDIV 4
`endif
`ifndef FBDIV
`define FBDIV 18
`endif
`ifndef ODIV
`define ODIV 8
`endif
module top(input clk, output uart_tx, input uart_rx);
  wire clkf, lock;
  rPLL #(.FCLKIN("27.0"), .IDIV_SEL(`IDIV), .FBDIV_SEL(`FBDIV), .ODIV_SEL(`ODIV)) pll (
    .CLKOUTP(), .CLKOUTD(), .CLKOUTD3(), .RESET(1'b0), .RESET_P(1'b0), .CLKFB(1'b0),
    .FBDSEL(6'b0), .IDSEL(6'b0), .ODSEL(6'b0), .PSDA(4'b0), .DUTYDA(4'b0), .FDLY(4'b0),
    .CLKIN(clk), .CLKOUT(clkf), .LOCK(lock));
  wire tx; assign uart_tx = tx;

  // ---------------- 27 MHz domena ----------------
  localparam CLRT = 24'd27000, RUNT = 24'd13824000, STOPT = 24'd27000; // okno 0,512 s jako na iCE40
  reg [2:0] st = 0;           // 0 CLR,1 RUN,2 STOP,3 READ,4 CONV,5 PRINT
  reg [23:0] tm = 0;
  reg run = 0, clr = 1;
  reg [2:0] lk = 0; reg lockok = 1;
  always @(posedge clk) lk <= {lk[1:0], lock};

  // merak kmitoctu: hrana dělicky /4096 ze rychle domeny
  wire divtop;
  reg [2:0] ds = 0; reg [23:0] edges = 0;
  always @(posedge clk) ds <= {ds[1:0], divtop};

  // synchronizace kvazistatickych vysledku
  wire [15:0] ecnt_f; wire stk_f;
  reg [16:0] e1 = 0, e2 = 0;
  always @(posedge clk) begin e1 <= {stk_f, ecnt_f}; e2 <= e1; end

  reg [23:0] fk = 0, tt = 0; reg [15:0] ee = 0; reg ss = 0, ll = 0;

  // konverze na desitkove cislice
  reg [4:0] di = 0; reg [26:0] v = 0; reg [3:0] dig [0:18];
  reg [26:0] pw;
  always @* case (di)
    0: pw=100000; 1: pw=10000; 2: pw=1000; 3: pw=100; 4: pw=10; 5: pw=1;
    6: pw=10000000; 7: pw=1000000; 8: pw=100000; 9: pw=10000; 10: pw=1000; 11: pw=100; 12: pw=10; 13: pw=1;
    14: pw=10000; 15: pw=1000; 16: pw=100; 17: pw=10; default: pw=1;
  endcase

  // UART
  reg [5:0] ci = 0; reg [7:0] ch;
  reg [9:0] sh = 10'h3ff; reg [3:0] nb = 0; reg [7:0] bd = 0; reg busy = 0;
  assign tx = sh[0];
  function [7:0] D(input [3:0] d); D = 8'h30 + d; endfunction
  always @* case (ci)
    0: ch="F"; 1: ch="="; 2: ch=D(dig[0]); 3: ch=D(dig[1]); 4: ch=D(dig[2]); 5: ch=D(dig[3]); 6: ch=D(dig[4]); 7: ch=D(dig[5]);
    8: ch=" "; 9: ch="L"; 10: ch="="; 11: ch=ll?"1":"0"; 12: ch=" "; 13: ch="T"; 14: ch="=";
    15: ch=D(dig[6]); 16: ch=D(dig[7]); 17: ch=D(dig[8]); 18: ch=D(dig[9]); 19: ch=D(dig[10]); 20: ch=D(dig[11]); 21: ch=D(dig[12]); 22: ch=D(dig[13]);
    23: ch=" "; 24: ch="E"; 25: ch="="; 26: ch=D(dig[14]); 27: ch=D(dig[15]); 28: ch=D(dig[16]); 29: ch=D(dig[17]); 30: ch=D(dig[18]);
    31: ch=" "; 32: ch="S"; 33: ch="="; 34: ch=ss?"1":"0"; 35: ch=8'h0d; default: ch=8'h0a;
  endcase

  integer i;
  always @(posedge clk) begin
    // vysilac
    if (busy) begin
      if (bd == 233) begin bd <= 0; sh <= {1'b1, sh[9:1]}; nb <= nb + 1; if (nb == 9) busy <= 0; end
      else bd <= bd + 1;
    end
    case (st)
      0: begin clr <= 1; run <= 0; tm <= tm + 1; if (tm == CLRT) begin tm <= 0; st <= 1; clr <= 0; edges <= 0; lockok <= 1; end end
      1: begin run <= 1; tm <= tm + 1; if (ds[2:1] == 2'b01) edges <= edges + 1; if (!lk[2]) lockok <= 0;
               if (tm == RUNT) begin tm <= 0; st <= 2; run <= 0; end end
      2: begin tm <= tm + 1; if (tm == STOPT) begin tm <= 0; st <= 3; end end
      3: begin fk <= {edges[20:0], 3'b0}; tt <= {edges[14:0], 9'b0}; ee <= e2[15:0]; ss <= e2[16]; ll <= lockok & lk[2];
               di <= 0; v <= {edges[20:0], 3'b0}; for (i = 0; i < 19; i = i + 1) dig[i] <= 0; st <= 4; end
      4: begin
           if (v >= pw) begin v <= v - pw; dig[di] <= dig[di] + 1; end
           else begin
             di <= di + 1;
             if (di == 5) v <= tt; else if (di == 13) v <= ee;
             if (di == 18) begin st <= 5; ci <= 0; end
           end
         end
      5: if (!busy) begin
           sh <= {1'b1, ch, 1'b0}; busy <= 1; nb <= 0; bd <= 0; ci <= ci + 1;
           if (ci == 36) begin st <= 0; tm <= 0; end
         end
    endcase
  end


  // ---------------- rychla domena ----------------
  fastpart fp(.clk(clkf), .run_a(run), .clr_a(clr), .ecnt(ecnt_f), .sticky(stk_f), .divtop(divtop));
endmodule

module fastpart(input clk, input run_a, input clr_a, output reg [15:0] ecnt = 0, output reg sticky = 0, output divtop);
  // asynchronni ripple delicka /4096
  reg [11:0] d = 0;
  always @(posedge clk) d[0] <= ~d[0];
  genvar g;
  generate for (g = 1; g < 12; g = g + 1) begin : rip
    always @(posedge d[g-1]) d[g] <= ~d[g];
  end endgenerate
  assign divtop = d[11];

  reg [1:0] rs = 0, cs = 0;
  always @(posedge clk) begin rs <= {rs[0], run_a}; cs <= {cs[0], clr_a}; end

  // rizeni faze: 3bit citac, predekodovane povoleni
  integer int_i, j;
  reg [2:0] pc = 0; reg [7:0] ph = 0;
  always @(posedge clk) begin
    pc <= pc + 1;
    for (j = 0; j < 8; j = j + 1) ph[j] <= (pc == ((j + 7) & 7));
  end

  // LFSR 64 bitu (XNOR), operandy
  reg [63:0] lf = 0;
  always @(posedge clk) if (ph[0]) lf <= {lf[62:0], ~(lf[63] ^ lf[62] ^ lf[60] ^ lf[59])};
  wire [31:0] s = lf[31:0], k = lf[63:32];

  function [31:0] rnd(input [31:0] a, input [31:0] b);
    rnd = (a + {b[12:0], b[31:13]}) ^ {a[24:0], a[31:25]} ^ (b & {a[3:0], a[31:4]});
  endfunction
  wire [31:0] y1 = rnd(s, k);
`ifndef TWOROUND
  wire [31:0] y0 = y1 ^ {k[7:0], k[31:8]};
`else
  wire [31:0] y0 = rnd(y1, k ^ 32'h9E3779B9);
`endif
`ifdef SIMDELAY
  wire [31:0] y;
  assign #(`SIMDELAY) y = y0;   // simulovane zpozdeni merene cesty
`else
  wire [31:0] y = y0;
`endif

  reg [31:0] t = 0, r = 0, x = 0; reg [7:0] o8 = 0; reg ep = 0, inc = 0, clrr = 0;
  always @(posedge clk) begin
    if (ph[1]) t <= y;        // testovany: po 1 taktu
    if (ph[7]) r <= y;        // referencni: po 7 taktech
    if (ph[0]) x <= t ^ r;
    if (ph[1]) for (int_i = 0; int_i < 8; int_i = int_i + 1) o8[int_i] <= |x[int_i*4 +: 4];
    if (ph[2]) ep <= |o8;
    // predregistrovane rizeni citace chyb (kratke cesty)
    inc <= rs[1] && ph[3] && ep && !ecnt[15];
    clrr <= cs[1];
    if (clrr) begin ecnt <= 0; sticky <= 0; end
    else if (inc) begin sticky <= 1; ecnt <= ecnt + 1; end
  end
endmodule
