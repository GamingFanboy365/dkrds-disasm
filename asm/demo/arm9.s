@ Diddy Kong Racing DS (demo) -- arm9
	.syntax unified
	.cpu arm946e-s
	.include "include/macros.inc"
	.include "asm/demo/arm9_ext.inc"

	.section .main, "ax"
	.include "asm/demo/arm9/main_02000000.s"
	.include "asm/demo/arm9/main_020040d0.s"
	.include "asm/demo/arm9/main_02008234.s"

	.section .itcm, "ax"
	.include "asm/demo/arm9/itcm_01ff8000.s"
	.include "asm/demo/arm9/itcm_01ffc004.s"

	.section .dtcm, "ax"
	.include "asm/demo/arm9/dtcm_027e0000.s"

	.section .autoload_list, "ax"
	.include "asm/demo/arm9/autoload_list_022480e0.s"

