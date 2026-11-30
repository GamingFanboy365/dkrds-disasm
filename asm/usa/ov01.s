@ Diddy Kong Racing DS (usa) -- ov01
	.syntax unified
	.cpu arm946e-s
	.include "include/macros.inc"
	.include "asm/usa/ov01_ext.inc"

	.section .text, "ax"
	.include "asm/usa/ov01/text_020e2200.s"
	.include "asm/usa/ov01/text_020e6218.s"
	.include "asm/usa/ov01/text_020ea23c.s"
	.include "asm/usa/ov01/text_020ee2c4.s"
	.include "asm/usa/ov01/text_020f236c.s"
	.include "asm/usa/ov01/text_020f65a4.s"

