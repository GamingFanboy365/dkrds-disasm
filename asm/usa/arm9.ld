/* usa arm9 */
SECTIONS {
  .main 0x02000000 : AT(0x02000000) { *(.main) }
  .itcm 0x01ff8000 : AT(0x0209e2a0) { *(.itcm) }
  .dtcm 0x027e0000 : AT(0x020a6200) { *(.dtcm) }
  .autoload_list 0x020a6280 : AT(0x020a6280) { *(.autoload_list) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
