`timescale 1ns/1ps
module tb;
  reg clk = 0; always #5 clk = ~clk;   // 100 MHz, perioda 10 ns
  reg run = 0, clr = 1;
  wire [15:0] e; wire s; wire dv;
  fastpart dut(.clk(clk), .run_a(run), .clr_a(clr), .ecnt(e), .sticky(s), .divtop(dv));
  initial begin
    #200 clr = 0; #20 run = 1;
    #80000 run = 0; #100;
    $display("SIMDELAY=%0s testu~%0d E=%0d S=%0d", `DLY, 80000/80, e, s);
    $finish;
  end
endmodule
