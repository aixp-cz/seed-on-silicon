`timescale 1ns/1ps
// tb_w.v: rychla domena top_w.v; pro kazdy rezim M spocita testy s chybou.
// -DADDSIM=d : ripple model s d ns na bit prenosu;  -DSIMDELAY=d : jednotne zpozdeni cele cesty
`ifndef P
`define P 10
`endif
module tb;
  reg clk = 0; always #(`P/2.0) clk = ~clk;
  reg run = 0, clr = 1; reg [2:0] mode = 0;
  wire [15:0] ecnt; wire stk, dt;
  fastpart fp(.clk(clk), .run_a(run), .clr_a(clr), .mode_a(mode), .ecnt(ecnt), .sticky(stk), .divtop(dt));
  integer m, NT; real tl;
`ifdef ADDSIM
  // doba od zmeny lf po posledni zmenu sum[31] (jen informativne, mereno v M=1)
  real tch, tmax; initial tmax = 0;
  always @(fp.lf) tl = $realtime;
  always @(fp.sum[31]) begin tch = $realtime - tl; if (mode == 1 && run && tch > tmax) tmax = tch; end
`endif
  initial begin
    NT = 4000;
    // inicializace LFSR jako na desce (nekolik tisic kroku), pak rezimy
    repeat (20000) @(posedge clk);
    for (m = 0; m <= 4; m = m + 1) begin
      mode = m; clr = 1; run = 0; repeat (64) @(posedge clk);
      clr = 0; repeat (8) @(posedge clk); run = 1;
      repeat (NT * 8) @(posedge clk);
      run = 0; repeat (16) @(posedge clk);
      $display("M=%0d testu=%0d chyb=%0d", m, NT, ecnt);
    end
`ifdef ADDSIM
    $display("M=1: max zpozdeni zmeny sum[31] po zmene lf = %0.2f ns (31 x %0.2f = %0.2f)", tmax, `ADDSIM, 31.0 * `ADDSIM);
`endif
    $finish;
  end
endmodule
