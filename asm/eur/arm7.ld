/* eur arm7 */
SECTIONS {
  .main 0x02380000 : AT(0x02380000) { *(.main) }
  .wram 0x037f8000 : AT(0x023801b0) { *(.wram) }
  .mainmem 0x027e0000 : AT(0x0238daf4) { *(.mainmem) }
  .autoload_list 0x023a5fe4 : AT(0x023a5fe4) { *(.autoload_list) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
