/* usa ov05 */
SECTIONS {
  .text 0x02101380 : AT(0x02101380) { *(.text) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
