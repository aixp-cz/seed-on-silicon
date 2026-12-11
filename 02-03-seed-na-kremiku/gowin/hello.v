// Primer 20K dock: 27 MHz, UART 115200 8N1, radek "HELLO n" 2x za sekundu
module top(input clk, output uart_tx, input uart_rx);
  reg [23:0] tm = 0; reg go = 0; reg [7:0] n = 0;
  always @(posedge clk) begin go <= 0; if (tm == 13499999) begin tm <= 0; go <= 1; n <= n + 1; end else tm <= tm + 1; end
  reg [3:0] ci = 0; reg [7:0] ch; reg [9:0] sh = 10'h3ff; reg [3:0] nb = 0; reg [7:0] bd = 0; reg busy = 0, act = 0;
  assign uart_tx = sh[0];
  always @* case (ci)
    0: ch="H"; 1: ch="E"; 2: ch="L"; 3: ch="L"; 4: ch="O"; 5: ch=" ";
    6: ch=8'h30 + n[7:4]; 7: ch=8'h30 + n[3:0]; 8: ch=8'h0d; default: ch=8'h0a; endcase
  always @(posedge clk) begin
    if (busy) begin if (bd == 233) begin bd <= 0; sh <= {1'b1, sh[9:1]}; nb <= nb + 1; if (nb == 9) busy <= 0; end else bd <= bd + 1; end
    if (go) begin act <= 1; ci <= 0; end
    else if (act && !busy) begin sh <= {1'b1, ch, 1'b0}; busy <= 1; nb <= 0; bd <= 0; ci <= ci + 1; if (ci == 9) act <= 0; end
  end
endmodule
