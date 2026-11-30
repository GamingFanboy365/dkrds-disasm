/* eur ov05 */
SECTIONS {
  .text 0x02104700 : AT(0x02104700) { *(.text) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
