/* proto arm7 */
SECTIONS {
  .main 0x037f8000 : AT(0x037f8000) { *(.main) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
