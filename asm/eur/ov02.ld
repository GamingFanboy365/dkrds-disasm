/* eur ov02 */
SECTIONS {
  .text 0x020e4b20 : AT(0x020e4b20) { *(.text) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
