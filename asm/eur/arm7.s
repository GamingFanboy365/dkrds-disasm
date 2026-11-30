@ Diddy Kong Racing DS (eur) -- arm7
	.syntax unified
	.cpu arm7tdmi
	.include "include/macros.inc"
	.include "asm/eur/arm7_ext.inc"

	.section .main, "ax"
	.include "asm/eur/arm7/main_02380000.s"

	.section .wram, "ax"
	.include "asm/eur/arm7/wram_037f8000.s"
	.include "asm/eur/arm7/wram_037fc064.s"
	.include "asm/eur/arm7/wram_03800080.s"
	.include "asm/eur/arm7/wram_0380410c.s"

	.section .mainmem, "ax"
	.include "asm/eur/arm7/mainmem_027e0000.s"
	.include "asm/eur/arm7/mainmem_027e435c.s"
	.include "asm/eur/arm7/mainmem_027e8418.s"
	.include "asm/eur/arm7/mainmem_027ec458.s"
	.include "asm/eur/arm7/mainmem_027f05bc.s"
	.include "asm/eur/arm7/mainmem_027f4670.s"

	.section .autoload_list, "ax"
	.include "asm/eur/arm7/autoload_list_023a5fe4.s"

