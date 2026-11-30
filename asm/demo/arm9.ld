/* demo arm9 */
SECTIONS {
  .main 0x02000000 : AT(0x02000000) { *(.main) }
  .itcm 0x01ff8000 : AT(0x02240560) { *(.itcm) }
  .dtcm 0x027e0000 : AT(0x022470a0) { *(.dtcm) }
  .autoload_list 0x022480e0 : AT(0x022480e0) { *(.autoload_list) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
