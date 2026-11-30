@ Diddy Kong Racing DS (demo) -- arm7
	.syntax unified
	.cpu arm7tdmi
	.include "include/macros.inc"
	.include "asm/demo/arm7_ext.inc"

	.section .main, "ax"
	.include "asm/demo/arm7/main_02380000.s"

	.section .wram, "ax"
	.include "asm/demo/arm7/wram_037f8000.s"
	.include "asm/demo/arm7/wram_037fc078.s"
	.include "asm/demo/arm7/wram_038000dc.s"
	.include "asm/demo/arm7/wram_0380413c.s"
	.include "asm/demo/arm7/wram_038081cc.s"

	.section .mainmem, "ax"
	.include "asm/demo/arm7/mainmem_027e0000.s"
	.include "asm/demo/arm7/mainmem_027e4344.s"
	.include "asm/demo/arm7/mainmem_027e83f4.s"
	.include "asm/demo/arm7/mainmem_027ec434.s"
	.include "asm/demo/arm7/mainmem_027f0598.s"
	.include "asm/demo/arm7/mainmem_027f4640.s"

	.section .autoload_list, "ax"
	.include "asm/demo/arm7/autoload_list_023a89a8.s"

