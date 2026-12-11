module fastpart(input clk, input run_a, input clr_a, input [2:0] mode_a, output reg [15:0] ecnt = 0, output reg sticky = 0, output divtop);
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
  // rezim: kvazistaticky, meni se jen v CLR (1 ms); 2 synchronizacni registry + predregistrovane wm/smask
  reg [2:0] ms0 = 0, ms1 = 0; reg wm = 0; reg [31:0] smask = 0;
  always @(posedge clk) begin
    ms0 <= mode_a; ms1 <= ms0;
    wm <= (ms1 != 0);
    case (ms1)
      3'd1: smask <= 32'hFFFFFFFF;   // prenos bit0 -> bit31 (31 kroku), sum[31] se meni
      3'd2: smask <= 32'h00FFFFFF;   // L=24: sum[24] se meni
      3'd3: smask <= 32'h0000FFFF;   // L=16
      3'd4: smask <= 32'h000000FF;   // L=8
      default: smask <= 32'h0;
    endcase
  end
  // nejhorsi operandy: s = smask (konstanta), k strida 0 / 1<<13, tj. rotl(k,19) strida 0 / 1
  //   => soucet strida smask a smask+1 (=smask+1 preteka pres L bitu); kazdy test meni horni bit retezu
  reg [63:0] lf = 0;
  always @(posedge clk) if (ph[0])
    lf <= wm ? {18'b0, ~lf[45], 13'b0, smask}
             : {lf[62:0], ~(lf[63] ^ lf[62] ^ lf[60] ^ lf[59])};
  wire [31:0] s = lf[31:0], k = lf[63:32];

  function [31:0] rnd(input [31:0] a, input [31:0] b);
    rnd = (a + {b[12:0], b[31:13]}) ^ {a[24:0], a[31:25]} ^ (b & {a[3:0], a[31:4]});
  endfunction
`ifdef ADDSIM
  // simulacni model: ripple scitacka s per-bit zpozdenim prenosu `ADDSIM (zpozdeni roste s delkou prenosu)
  wire [31:0] ab = {k[12:0], k[31:13]};
  wire [32:0] cy; assign cy[0] = 1'b0;
  genvar gi;
  generate for (gi = 0; gi < 32; gi = gi + 1) begin : rc
    assign #(`ADDSIM) cy[gi+1] = (s[gi] & ab[gi]) | (s[gi] & cy[gi]) | (ab[gi] & cy[gi]);
  end endgenerate
  wire [31:0] sum = s ^ ab ^ cy[31:0];
  wire [31:0] y1 = sum ^ {s[24:0], s[31:25]} ^ (k & {s[3:0], s[31:4]});
`else
  wire [31:0] y1 = rnd(s, k);
`endif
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
