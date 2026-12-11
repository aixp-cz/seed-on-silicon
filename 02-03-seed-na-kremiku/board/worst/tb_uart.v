`timescale 1ns/1ps
// tb_uart.v: cely top_w (zkracena okna), PLL nahrazena stubem; dekoduje UART a vypise radky (overeni pole M)
module SB_PLL40_2_PAD #(parameter FEEDBACK_PATH="", parameter [3:0] DIVR=0, parameter [6:0] DIVF=0, parameter [2:0] DIVQ=0, parameter [2:0] FILTER_RANGE=0)
  (input PACKAGEPIN, output PLLOUTGLOBALA, output reg PLLOUTGLOBALB = 0, output LOCK, input RESETB, input BYPASS);
  assign PLLOUTGLOBALA = PACKAGEPIN; assign LOCK = 1'b1;
  always #5 PLLOUTGLOBALB = ~PLLOUTGLOBALB;   // 100 MHz
endmodule
module tb;
  reg c12 = 0; always #41.667 c12 = ~c12;
  wire tx, lr, lg, lb;
  top dut(.clk12(c12), .tx(tx), .rx(1'b1), .led_r(lr), .led_g(lg), .led_b(lb));
  integer n = 0, i; reg [7:0] b; reg [8*64-1:0] s = 0;
  always @(negedge tx) begin
    #(8680.6*1.5);
    for (i = 0; i < 8; i = i + 1) begin b[i] = tx; #8680.6; end
    if (b == 8'h0a) begin $display("RADEK: %0s", s); s = 0; n = n + 1; if (n == 7) $finish; end
    else if (b != 8'h0d) s = {s[8*63-1:0], b};
  end
endmodule
