@ Diddy Kong Racing DS (usa) -- ov04
	.syntax unified
	.cpu arm946e-s
	.include "include/macros.inc"
	.include "asm/usa/ov04_ext.inc"

	.section .text, "ax"
	.include "asm/usa/ov04/text_020e2200.s"
	.include "asm/usa/ov04/text_020e6248.s"

