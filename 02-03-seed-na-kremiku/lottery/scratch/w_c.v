module top(input clk, input din, output dout);
  wire [95:0] sr; // mem_rdata[31:0], irq[31:0], pcpi_rd[31:0]
  wire [3:0] sc;  // resetn-ish, mem_ready, pcpi_wr, pcpi_ready (cast)
  lot_shift #(100) s(.clk(clk), .din(din), .q({sc, sr}));
  wire trap, mem_valid, mem_instr, pcpi_valid, mem_la_read, mem_la_write, trace_valid;
  wire [3:0] mem_wstrb, mem_la_wstrb; wire [31:0] mem_addr, mem_wdata, pcpi_insn, mem_la_addr, mem_la_wdata, eoi;
  wire [35:0] trace_data;
  picorv32 #(.ENABLE_MUL(1), .ENABLE_DIV(1), .BARREL_SHIFTER(1), .COMPRESSED_ISA(1), .ENABLE_REGS_DUALPORT(0)) core(
    .clk(clk), .resetn(sc[0]), .trap(trap),
    .mem_valid(mem_valid), .mem_instr(mem_instr), .mem_ready(sc[1]),
    .mem_addr(mem_addr), .mem_wdata(mem_wdata), .mem_wstrb(mem_wstrb), .mem_rdata(sr[31:0]),
    .mem_la_read(mem_la_read), .mem_la_write(mem_la_write), .mem_la_addr(mem_la_addr),
    .mem_la_wdata(mem_la_wdata), .mem_la_wstrb(mem_la_wstrb),
    .pcpi_valid(pcpi_valid), .pcpi_insn(pcpi_insn), .pcpi_rs1(), .pcpi_rs2(),
    .pcpi_wr(sc[2]), .pcpi_rd(sr[95:64]), .pcpi_wait(1'b0), .pcpi_ready(sc[3]),
    .irq(sr[63:32]), .eoi(eoi), .trace_valid(trace_valid), .trace_data(trace_data));
  lot_xor_tree #(243) x(.clk(clk),
    .d({mem_addr, mem_wdata, mem_wstrb, mem_la_addr, mem_la_wdata, mem_la_wstrb, pcpi_insn, eoi, trace_data, trap, mem_valid, mem_instr, pcpi_valid, mem_la_read, mem_la_write, trace_valid}), .q(dout));
endmodule
