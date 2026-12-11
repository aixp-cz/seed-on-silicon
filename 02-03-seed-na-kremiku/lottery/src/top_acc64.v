module top(input clk, input din, output dout);
  wire [63:0] sr; reg [63:0] b, acc;
  lot_shift #(64) s(.clk(clk), .din(din), .q(sr));
  always @(posedge clk) begin b <= sr; acc <= acc + b; end
  lot_xor_tree #(64) x(.clk(clk), .d(acc), .q(dout));
endmodule
