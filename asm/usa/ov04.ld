/* usa ov04 */
SECTIONS {
  .text 0x020e2200 : AT(0x020e2200) { *(.text) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
