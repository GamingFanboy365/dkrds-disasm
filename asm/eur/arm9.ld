/* eur arm9 */
SECTIONS {
  .main 0x02000000 : AT(0x02000000) { *(.main) }
  .itcm 0x01ff8000 : AT(0x020a0fc0) { *(.itcm) }
  .dtcm 0x027e0000 : AT(0x020a8f20) { *(.dtcm) }
  .autoload_list 0x020a8fa0 : AT(0x020a8fa0) { *(.autoload_list) }
  /DISCARD/ : { *(.ARM.attributes) *(.comment) }
}
