@ Diddy Kong Racing DS (proto) -- arm9
	.syntax unified
	.cpu arm946e-s
	.include "include/macros.inc"
	.include "asm/proto/arm9_ext.inc"

	.section .main, "ax"
	.include "asm/proto/arm9/main_02004000.s"
	.include "asm/proto/arm9/main_02008500.s"
	.include "asm/proto/arm9/main_0200ce0c.s"
	.include "asm/proto/arm9/main_02010e84.s"
	.include "asm/proto/arm9/main_0202e0fe.s"
	.include "asm/proto/arm9/main_0204fab2.s"
	.include "asm/proto/arm9/main_0205440a.s"

