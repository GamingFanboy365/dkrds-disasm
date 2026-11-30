@ Diddy Kong Racing DS (usa) -- ov03
	.syntax unified
	.cpu arm946e-s
	.include "include/macros.inc"
	.include "asm/usa/ov03_ext.inc"

	.section .text, "ax"
	.include "asm/usa/ov03/text_020e2200.s"
	.include "asm/usa/ov03/text_020e62e0.s"
	.include "asm/usa/ov03/text_020ea2e0.s"
	.include "asm/usa/ov03/text_020ee314.s"

