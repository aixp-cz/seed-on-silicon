// Kruhove oscilatory z LUT na iCE40UP5K (iCESugar). Stupen 0 = SB_LUT4 NAND(I0=posledni, I1=en) INIT 7777, ostatni invertor I0 INIT 5555.
module ring #(parameter N=3)(input en, output o);
  (* keep *) wire [N-1:0] s;
  (* keep *) SB_LUT4 #(.LUT_INIT(16'h7777)) u0(.O(s[0]), .I0(s[N-1]), .I1(en), .I2(1'b0), .I3(1'b0));
  genvar i;
  generate for (i = 1; i < N; i = i + 1) begin : st
    (* keep *) SB_LUT4 #(.LUT_INIT(16'h5555)) u(.O(s[i]), .I0(s[i-1]), .I1(1'b0), .I2(1'b0), .I3(1'b0));
  end endgenerate
  assign o = s[N-1];
endmodule

module rdiv(input c, output top);
  reg [9:0] d = 0;
  always @(posedge c) d[0] <= ~d[0];
  genvar g;
  generate for (g = 1; g < 10; g = g + 1) begin : rip
    always @(posedge d[g-1]) d[g] <= ~d[g];
  end endgenerate
  assign top = d[9];
endmodule

module top(input clk12, output tx, input rx);
  localparam NCH = 8;
  wire clk, clkf, lock;
  // PLL 276 MHz (DIVR 0, DIVF 45, DIVQ 1, FR 1); PLLOUTGLOBALA = 12 MHz z padu
  SB_PLL40_2_PAD #(.FEEDBACK_PATH("SIMPLE"), .DIVR(4'd0), .DIVF(7'd45), .DIVQ(3'd1), .FILTER_RANGE(3'd1)) pll (
    .PACKAGEPIN(clk12), .PLLOUTGLOBALA(clk), .PLLOUTGLOBALB(clkf), .LOCK(lock), .RESETB(1'b1), .BYPASS(1'b0));

  reg [5:0] en = 0;
  wire [NCH-1:0] src, dt;
  ring #(3)  r0(.en(en[0]), .o(src[0]));
  ring #(5)  r1(.en(en[1]), .o(src[1]));
  ring #(9)  r2(.en(en[2]), .o(src[2]));
  ring #(17) r3(.en(en[3]), .o(src[3]));
  ring #(33) r4(.en(en[4]), .o(src[4]));
  ring #(65) r5(.en(en[5]), .o(src[5]));
  assign src[6] = clkf;
  assign src[7] = clk;
  genvar g;
  generate for (g = 0; g < NCH; g = g + 1) begin : dv
    rdiv d(.c(src[g]), .top(dt[g]));
  end endgenerate

  // 12 MHz: okno 0,512 s = 6144000 taktu; F[kHz] = hrany*1024/0,512/1000 = 2*hrany
  localparam CLRT = 24'd120000, RUNT = 24'd6144000;
  reg [2:0] sy [0:NCH-1];
  reg [19:0] cnt [0:NCH-1];
  reg [1:0] st = 0; reg [23:0] tm = 0; reg [2:0] mode = 0;
  integer k;
  initial for (k = 0; k < NCH; k = k + 1) begin sy[k] = 0; cnt[k] = 0; end

  reg [2:0] ch = 0; reg [4:0] ci = 0; reg [2:0] di = 0; reg conv = 0;
  reg [21:0] v = 0; reg [3:0] dig [0:6]; reg [21:0] pw;
  always @* case (di) 0: pw=1000000; 1: pw=100000; 2: pw=10000; 3: pw=1000; 4: pw=100; 5: pw=10; default: pw=1; endcase
  reg [7:0] c8; reg [23:0] nm;
  always @* case (ch) 0: nm="003"; 1: nm="005"; 2: nm="009"; 3: nm="017"; 4: nm="033"; 5: nm="065"; 6: nm="PLL"; default: nm="C12"; endcase
  function [7:0] D(input [3:0] d); D = 8'h30 + d; endfunction
  always @* case (ci)
    0: c8="R"; 1: c8=" "; 2: c8="N"; 3: c8="="; 4: c8=nm[23:16]; 5: c8=nm[15:8]; 6: c8=nm[7:0]; 7: c8=" "; 8: c8="F"; 9: c8="=";
    10: c8=D(dig[0]); 11: c8=D(dig[1]); 12: c8=D(dig[2]); 13: c8=D(dig[3]); 14: c8=D(dig[4]); 15: c8=D(dig[5]); 16: c8=D(dig[6]);
    17: c8=" "; 18: c8="M"; 19: c8="="; 20: c8=(mode==0)?"A":(mode==7)?"Z":(8'h30+mode); 21: c8=8'h0d; default: c8=8'h0a;
  endcase
  reg [9:0] sh = 10'h3ff; reg [3:0] nb = 0; reg [6:0] bd = 0; reg busy = 0;
  assign tx = sh[0];

  always @(posedge clk) begin
    for (k = 0; k < NCH; k = k + 1) sy[k] <= {sy[k][1:0], dt[k]};
    if (busy) begin
      if (bd == 103) begin bd <= 0; sh <= {1'b1, sh[9:1]}; nb <= nb + 1; if (nb == 9) busy <= 0; end
      else bd <= bd + 1;
    end
    case (st)
      0: begin
           en <= (mode == 0) ? 6'b111111 : (mode == 7) ? 6'b000000 : (6'b1 << (mode - 1));
           for (k = 0; k < NCH; k = k + 1) cnt[k] <= 0;
           tm <= tm + 1; if (tm == CLRT) begin tm <= 0; st <= 1; end
         end
      1: begin
           for (k = 0; k < NCH; k = k + 1) if (sy[k][2:1] == 2'b01) cnt[k] <= cnt[k] + 1;
           tm <= tm + 1; if (tm == RUNT) begin tm <= 0; st <= 2; ch <= 0; conv <= 1; end
         end
      2: begin
           if (conv) begin
             v <= {cnt[ch], 1'b0}; di <= 0; for (k = 0; k < 7; k = k + 1) dig[k] <= 0; conv <= 0; st <= 3; ci <= 0;
           end
         end
      3: begin
           if (v >= pw) begin v <= v - pw; dig[di] <= dig[di] + 1; end
           else if (di == 6) begin st <= 2; conv <= 0; ci <= 0; di <= 7; end
           else di <= di + 1;
         end
    endcase
    if (st == 2 && !conv && di == 7 && !busy) begin
      sh <= {1'b1, c8, 1'b0}; busy <= 1; nb <= 0; bd <= 0; ci <= ci + 1;
      if (ci == 22) begin
        di <= 0;
        if (ch == NCH-1) begin st <= 0; tm <= 0; mode <= mode + 1; end
        else begin ch <= ch + 1; conv <= 1; end
      end
    end
  end
endmodule
