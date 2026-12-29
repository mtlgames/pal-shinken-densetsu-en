.psx
.open "tree/SLPS_003.46", 0x8000F800

; The original stack slot ends after 32 bytes at sym_remap[0].
; Reserve 256 bytes at B6100 in the retired katakana bitmap range.
; gp = 800B6E60. Both the first and subsequent reads must move.
.org 0x80014b10
    addiu a2,gp,-0xd60
.org 0x80014c44
    addiu a0,gp,-0xd60
.org 0x80014c54
    addiu a1,gp,-0xd60
.org 0x80014cd0
    addiu a2,gp,-0xd60

; The damage routine overwrites the trail byte of Japanese ha/ni.
.org 0x800517b8
    nop

; Centre an enemy tag using 3 px per ASCII letter instead of two per byte.
.org 0x8002f1f4
    sll s1,v0,1
    addu s1,s1,v0
    j 0x8002f214
    move s0,zero

; Keep the ASCII code in the decoded window. Map only on glyph lookup,
; so line wrapping still counts in half cells, including after a break.
.org 0x800811a0
    j glyph
    lui v1,0x4a4d
.org 0x800811bc
    nop
.org 0x800811c8
    nop
.org 0x80081498
    j wrap
    addiu v0,s3,0x7d80

; Menu text. Branch after the three colour codes and LF.
.org 0x80039180
    j init_row
    sb zero,0x1278(gp)
.org 0x80039284
    j menu
    ori a1,zero,8
.org 0x80039374
    j pair_feed
    nop
.org 0x800394a8
    j advance
    sra v0,v1,16
.org 0x800394bc
    addu s2,s2,a1

.org 0x800b6200
.area 0x300
glyph:
    sltiu v0,s3,0x7f
    beqz v0,wide
    ; The default in 805C0 is 14, while card windows use 12.
    ; Use 12 for badges, digits and double spaces in both contexts.
    ori t5,zero,12
    addiu t3,t3,1
    ori v0,zero,0x20
    beq s3,v0,hashed
    ori v0,zero,0x8260
    addu s3,s3,v0
    j hashed
    ori t5,zero,6
wide:
    addiu t3,t3,2
hashed:
    j 0x800811a8
    ori v1,v1,0xc96f
wrap:
    andi v0,v0,0xffff
    sltiu v0,v0,95
    bnez v0,half
    sltiu v0,s3,0xe0
    j 0x8008149c
    nop
half:
    j 0x800814a8
    ori t3,zero,1
init_row:
    sh zero,0x1e(sp)
    j 0x80039188
    lui at,0x800c
menu:
    beq v1,v0,linefeed
    sh a1,0x1c(sp)
    sltiu a1,v1,0x7f
    bnez a1,ascii
    nop
    lw a1,0x728(gp)
    ori v0,zero,0x81
    bne a1,s4,paired
    nop
    bne v1,v0,paired
    nop
    ; Inventory rows reserve 16 bytes then a full space and quantity.
    ; Pin the pad to the original byte column even after narrow glyphs.
    lhu a1,0x1e(sp)
    nop
    subu a1,s0,a1
    sll a1,a1,2
    addu s2,s5,a1
paired:
    j 0x80039294
    sll v1,v1,8
ascii:
    addiu s0,s0,1
    addiu v1,v1,-0x21
    ori a1,zero,6
    bltz v1,blank
    sh a1,0x1c(sp)
    j 0x80039384
    nop
linefeed:
    addiu s0,s0,1
pair_feed:
    sh s0,0x1e(sp)
    lbu v0,0x8b4(gp)
    addiu s2,s5,-8
    addu s1,s1,v0
blank:
    j 0x80039444
    nop
advance:
    lhu a1,0x1c(sp)
    j 0x800394b0
    addu v0,s4,v0
.endarea
.close
