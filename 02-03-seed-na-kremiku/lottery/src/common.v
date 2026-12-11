// Spolecne pomucky obalu: posuvny registr vstupu a registrovany XOR strom vystupu
module lot_xor_tree #(parameter W = 64) (input clk, input [W-1:0] d, output reg q);
  localparam N = (W + 7) / 8;
  wire [8*N-1:0] dp = {{(8*N-W){1'b0}}, d};
  reg [N-1:0] s1;
  integer i;
  always @(posedge clk) begin
    for (i = 0; i < N; i = i + 1) s1[i] <= ^dp[8*i +: 8];
    q <= ^s1;
  end
endmodule
module lot_shift #(parameter W = 64) (input clk, input din, output reg [W-1:0] q);
  always @(posedge clk) q <= {q[W-2:0], din};
endmodule
