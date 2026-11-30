/* proto arm9 */
SECTIONS {
  .main 0x02004000 : AT(0x02004000) { *(.main) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
