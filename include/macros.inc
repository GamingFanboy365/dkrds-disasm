@ Shared assembler macros for the generated disassembly.

	.macro arm_func_start name
	.arm
	.global \name
	.type \name, %function
	.endm

	.macro thumb_func_start name
	.thumb
	.global \name
	.thumb_func
	.type \name, %function
	.endm

@ _lowreg out, rN  ->  .set out, N   (r0-r7 only)
	.macro _lowreg out, reg
	.irp n, 0,1,2,3,4,5,6,7
	.ifc \reg, r\n
	.set \out, \n
	.endif
	.endr
	.endm

@ Thumb "adds/subs rd, rn, #imm3" (encoding T1) with rd == rn.
@ GNU as always picks the 8-bit-immediate form (T2) for this, so the
@ original compiler output has to be spelled out.
	.macro adds3 rd, rn, imm
	_lowreg _rd_, \rd
	_lowreg _rn_, \rn
	.short 0x1c00 | ((\imm) << 6) | (_rn_ << 3) | _rd_
	.endm

	.macro subs3 rd, rn, imm
	_lowreg _rd_, \rd
	_lowreg _rn_, \rn
	.short 0x1e00 | ((\imm) << 6) | (_rn_ << 3) | _rd_
	.endm
