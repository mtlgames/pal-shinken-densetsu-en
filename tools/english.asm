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

; Centre an enemy tag. s1 is half its width.
.org 0x8002f1f4
.ifdef FINAL
    j tag_width             ; the width of its letters
    addiu a0,sp,0x11
.else
    sll s1,v0,1             ; 3 px per ASCII letter instead of two per byte
    addu s1,s1,v0
    j 0x8002f214
    move s0,zero
.endif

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

.ifdef FINAL
; A menu letter is drawn 11 rows high. The English descenders use the cell's twelfth row too.
.org 0x80039400
    ori a3,zero,12
.org 0x80039430
    ori a3,zero,12

; Each letter of a tag draws 8 px of the tag's ground, past the frame after a narrow letter: draw its own width.
.org 0x80039458
    lhu a2,0x1c(sp)

; 0x5C is the yen sign in English, and it may stand right before a $ variable: drop the loader's escape check.
.org 0x80014b54
    nop

; The window loader decodes up to 512 halfwords, then cuts the text at halfword 255. English loads run longer
; than the Japanese (at most 213), and nothing else uses the upper half: drop the cut. insert.py checks the length.
.org 0x8008079c
    nop

; An item name of odd length ends in a pad space for the menu's pair reader (insert.py): drop it when the name
; is copied into a message, or "Got Cheese Sandwich ." shows.
.org 0x80031550
    j item_name

; Memory card title: the BIOS card manager reads Shift-JIS only, so format the level without the location.
.org 0x80026830
    addiu a2,sp,0x28

; Word sprites replace the 16x16 kanji cells (commands, tabs, badges).
.org 0x8002d840
    jal icon_clip
.org 0x8002d8f4             ; the "done" mark over a face in battle
    jal icon_clip
.org 0x80036908
    jal icon_sprite
.org 0x80034990
    jal icon_sprite
.org 0x800349e8
    jal icon_sprite
.org 0x80034b20
    jal icon_sprite
.org 0x80034b44
    jal icon_sprite

; Damage and other numbers in battle messages, in the same letters as the words around them.
.org 0x800314c4
    jal message_number

; "Who it works on" badge pairs: ENEMY/ALLY is 24 wide and ALL/ONE 16. Put the second plate after the first. In
; shops the pair covers x 176 to 217, between the longest effect text (ends at 175) and the money purse (218).
.org 0x80034b38
    addiu v0,s3,0x15

; A scenario variable ({var:...5601}) is printed in upper case and full width: "Radio" showed as wide "RADIO ".
; Copy the formatted value as it is, without an item name's pad space. s4 + gp[14] = where it goes.
.org 0x80014040
.area 0xd0
    lw a0,0x14(gp)
    addiu a1,sp,0x10
    jal 0x800618b4          ; strcpy
    addu a0,a0,s4
    lw a0,0x14(gp)
    jal 0x800618f8          ; strlen
    addu a0,a0,s4
    blez v0,var_done
    lw a0,0x14(gp)
    addiu v0,v0,-1
    addu a0,a0,s4
    addu a0,a0,v0
    lbu v1,0(a0)
    ori v0,zero,0x20
    bne v1,v0,var_done
    nop
    sb zero,0(a0)
var_done:
    j 0x80014114
    nop
.endarea

; The scales minigame wrote each pan's weight as a column: tens, the kanji ten, ones, kan. Write the number on one
; row with the unit below. s0 pan, s1 ones, s2 x, s3 tens; the routine's end restores them. The first instruction
; is a branch delay slot. Drawing: a0 u, a1 v, a2 w, a3 h, then x, y, depth on the stack.
.org 0x8005a5b0
.area 0x26c
    move s0,zero
    lui v0,0x800b           ; as before: the sheet's palette
    lhu v0,0x7ebc(v0)
    lui at,0x800c
    addiu v0,v0,9
    sh v0,-0x7de8(at)
pan:
    addu v0,gp,s0
    lbu s1,0xb79(v0)
    ori s2,zero,0x3c
    beqz s0,weigh
    ori v0,zero,10
    ori s2,zero,0xf5
weigh:
    divu s1,v0
    mflo s3
    mfhi s1
    ori v1,zero,0x48
    sw v1,0x14(sp)
    sw v0,0x18(sp)
    beqz s3,ones
    sw s2,0x10(sp)
    addiu v0,s2,-4
    sw v0,0x10(sp)
    sll a0,s3,4
    ori a1,zero,0xc0
    ori a2,zero,16
    jal 0x8006df98
    ori a3,zero,16
    addiu v0,s2,5
    sw v0,0x10(sp)
ones:
    sll a0,s1,4
    ori a1,zero,0xc0
    ori a2,zero,16
    jal 0x8006df98
    ori a3,zero,16
    sw s2,0x10(sp)
    ori v0,zero,0x55
    sw v0,0x14(sp)
    ori a0,zero,0xb0
    ori a1,zero,0xc0
    ori a2,zero,16
    jal 0x8006df98
    ori a3,zero,16
    beqz s0,pan
    ori s0,zero,1
    j 0x8005a81c
    nop
.endarea
.endif

.org 0x800b6200
.area 0x43e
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
.ifdef FINAL
    ; proportional advance from the width table (tools/menufont.py)
    lui a1,hi(widths-0x20)
    addu a1,a1,v1
    lbu a1,lo(widths-0x20)(a1)
    addiu s0,s0,1
    addiu v1,v1,-0x21
.else
    addiu s0,s0,1
    addiu v1,v1,-0x21
    ori a1,zero,6
.endif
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

.ifdef FINAL
; a0 dst, a1 the item name, s3 + s0 = a0. The copier returns the bytes it wrote; s0 counts the message.
item_name:
    jal 0x80031300
    nop
    blez v0,item_done
    addu s0,s0,v0
    addu v1,s3,s0
    lbu v1,-1(v1)
    ori v0,zero,0x20
    bne v1,v0,item_done
    nop
    addiu s0,s0,-1
item_done:
    j 0x8003161c
    nop

; a0 = the tag's text after its colour byte.
tag_width:
    move s1,zero
    lui a1,hi(widths-0x20)
tag_next:
    lbu v0,0(a0)
    addiu a0,a0,1
    beqz v0,tag_done
    addu v0,v0,a1
    lbu v0,lo(widths-0x20)(v0)
    b tag_next
    addu s1,s1,v0
tag_done:
    sra s1,s1,1
    j 0x8002f214
    move s0,zero

; {number} in a battle message: the game writes full-width digits (82 4F to 82 58, no padding) at a0. Make each one
; ASCII and return the new length, which the caller adds to its place in the message.
message_number:
    addiu sp,sp,-0x18
    sw ra,0x10(sp)
    jal 0x80031b70
    sw a0,0x14(sp)
    lw a0,0x14(sp)
    lw ra,0x10(sp)
    srl v0,v0,1
    move t1,a0
    move t2,v0
number_next:
    lbu t0,1(t1)
    addiu t1,t1,2
    addiu t0,t0,-0x1f
    sb t0,0(a0)
    addiu t2,t2,-1
    bgtz t2,number_next
    addiu a0,a0,1
    jr ra
    addiu sp,sp,0x18

; a0 u, a1 v, a2 w, a3 h, x at 0x10(sp), y at 0x14(sp). A 16x16 cell listed in icons is drawn as its word
; instead, centred on the old cell. Then on to the routine the caller meant to call.
icon_clip:
    lui t9,hi(0x80037930)
    j remap
    addiu t9,t9,lo(0x80037930)
icon_sprite:
    lui t9,hi(0x8006df98)
    addiu t9,t9,lo(0x8006df98)
remap:
    ori t0,zero,16
    bne a2,t0,draw
    nop
    bne a3,t0,draw
    nop
    lui t1,hi(icons)
    addiu t1,t1,lo(icons)
    andi t3,a0,0xff
    andi t4,a1,0xff
seek:
    lbu t0,0(t1)
    lbu t2,1(t1)
    bne t0,t3,next
    ori t5,zero,0xff
    beq t2,t4,found
    nop
next:
    bne t0,t5,seek
    addiu t1,t1,6
    j draw
    nop
found:
    lbu a0,2(t1)
    lbu a1,3(t1)
    lbu a2,4(t1)
    lbu a3,5(t1)
    ori t0,zero,16
    subu t2,t0,a2
    sra t2,t2,1
    lhu t3,0x10(sp)
    subu t4,t0,a3
    sra t4,t4,1
    addu t3,t3,t2
    sw t3,0x10(sp)
    lhu t3,0x14(sp)
    nop
    addu t3,t3,t4
    sw t3,0x14(sp)
draw:
    jr t9
    nop
widths:
    .incbin "widths.bin"
.align 4
icons:
    .incbin "icons.bin"
.endif
.endarea
.close
