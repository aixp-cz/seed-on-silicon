module top(input clk, input din, output dout);
  wire rst, q;
  lot_shift #(1) s(.clk(clk), .din(din), .q(rst));
  servant #(.memfile("blinky.hex"), .memsize(8192)) core(.wb_clk(clk), .wb_rst(rst), .q(q));
  lot_xor_tree #(8) x(.clk(clk), .d({7'b0, q}), .q(dout));
endmodule
