.syntax unified
.arm
.text
.global _start
.global div_int_signed
.global mod_int_signed
.global udiv32
_start:
    @ linha 1
    LDR r0, =const_0
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_1
    VLDR d0, [r0]
    VPOP {d1}
    VADD.F64 d0, d1, d0
    LDR r0, =result_0
    VSTR d0, [r0]

    @ linha 2
    LDR r0, =const_2
    VLDR d0, [r0]
    LDR r0, =mem_VAL
    VSTR d0, [r0]
    LDR r0, =result_1
    VSTR d0, [r0]

    @ linha 3
    LDR r0, =mem_VAL
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_3
    VLDR d0, [r0]
    VPOP {d1}
    VSUB.F64 d0, d1, d0
    VPUSH {d0}
    LDR r0, =const_1
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_4
    VLDR d0, [r0]
    VPOP {d1}
    VADD.F64 d0, d1, d0
    VPOP {d1}
    VADD.F64 d0, d1, d0
    LDR r0, =result_2
    VSTR d0, [r0]

    @ linha 4
    LDR r0, =const_3
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_1
    VLDR d0, [r0]
    VPOP {d1}
    VADD.F64 d0, d1, d0
    VPUSH {d0}
    LDR r0, =const_4
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_one
    VLDR d0, [r0]
    VPOP {d1}
    VSUB.F64 d0, d1, d0
    VPOP {d1}
    VMOV.F64 d3, d1
    VCVT.S32.F64 s0, d0
    VMOV r5, s0
    LDR r0, =const_one
    VLDR d2, [r0]
pow_loop_0:
    CMP r5, #0
    BEQ pow_fim_1
    VMUL.F64 d2, d2, d3
    SUB r5, r5, #1
    B pow_loop_0
pow_fim_1:
    VMOV.F64 d0, d2
    LDR r0, =result_3
    VSTR d0, [r0]

    @ linha 5
    LDR r0, =const_5
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_3
    VLDR d0, [r0]
    VPOP {d1}
    VCVT.S32.F64 s2, d1
    VCVT.S32.F64 s0, d0
    VMOV r0, s2
    VMOV r1, s0
    BL div_int_signed
    VMOV s4, r0
    VCVT.F64.S32 d0, s4
    LDR r0, =result_4
    VSTR d0, [r0]

    @ linha 6
    LDR r0, =const_5
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_0
    VLDR d0, [r0]
    VPOP {d1}
    VCVT.S32.F64 s2, d1
    VCVT.S32.F64 s0, d0
    VMOV r0, s2
    VMOV r1, s0
    BL mod_int_signed
    VMOV s4, r0
    VCVT.F64.S32 d0, s4
    LDR r0, =result_5
    VSTR d0, [r0]

    @ linha 7
    LDR r0, =result_4
    VLDR d0, [r0]
    LDR r0, =result_6
    VSTR d0, [r0]

    @ linha 8
    LDR r0, =const_2
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_3
    VLDR d0, [r0]
    VPOP {d1}
    VDIV.F64 d0, d1, d0
    VPUSH {d0}
    LDR r0, =const_1
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_3
    VLDR d0, [r0]
    VPOP {d1}
    VADD.F64 d0, d1, d0
    VPOP {d1}
    VADD.F64 d0, d1, d0
    LDR r0, =result_7
    VSTR d0, [r0]

    @ linha 9
    LDR r0, =result_5
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =result_6
    VLDR d0, [r0]
    VPOP {d1}
    VADD.F64 d0, d1, d0
    LDR r0, =result_8
    VSTR d0, [r0]

    @ linha 10
    LDR r0, =result_8
    VLDR d0, [r0]
    VPUSH {d0}
    LDR r0, =const_3
    VLDR d0, [r0]
    VPOP {d1}
    VMUL.F64 d0, d1, d0
    LDR r0, =result_9
    VSTR d0, [r0]

    B fim

fim:
    B fim

@ ----------------------------------------
@ div_int_signed
@ entrada:
@   r0 = dividendo
@   r1 = divisor
@ saida:
@   r0 = quociente inteiro com sinal
@ ----------------------------------------
div_int_signed:
    PUSH {r4-r7, lr}
    CMP r1, #0
    MOVEQ r0, #0
    POPEQ {r4-r7, pc}
    MOV r4, r0
    MOV r5, r1
    MOV r6, #0
    CMP r0, #0
    RSBLT r0, r0, #0
    EORLT r6, r6, #1
    CMP r1, #0
    RSBLT r1, r1, #0
    EORLT r6, r6, #1
    BL udiv32
    CMP r6, #0
    RSBNE r0, r0, #0
    POP {r4-r7, pc}

@ ----------------------------------------
@ mod_int_signed
@ entrada:
@   r0 = dividendo
@   r1 = divisor
@ saida:
@   r0 = resto
@ ----------------------------------------
mod_int_signed:
    PUSH {r4-r7, lr}
    CMP r1, #0
    MOVEQ r0, #0
    POPEQ {r4-r7, pc}
    MOV r4, r0
    MOV r5, r1
    BL div_int_signed
    MUL r6, r0, r5
    SUB r0, r4, r6
    POP {r4-r7, pc}

@ ----------------------------------------
@ udiv32
@ divisao inteira sem sinal, por software
@ entrada:
@   r0 = dividendo >= 0
@   r1 = divisor > 0
@ saida:
@   r0 = quociente
@ ----------------------------------------
udiv32:
    PUSH {r2-r4, lr}
    MOV r2, #0
    MOV r3, #0
    MOV r4, #32
udiv32_loop:
    SUBS r4, r4, #1
    MOV r2, r2, LSL #1
    MOV r3, r3, LSL #1
    ORR r3, r3, r0, LSR #31
    MOV r0, r0, LSL #1
    CMP r3, r1
    SUBCS r3, r3, r1
    ORRCS r2, r2, #1
    CMP r4, #0
    BNE udiv32_loop
    MOV r0, r2
    POP {r2-r4, pc}

.data
.align 3
const_0: .double 5.0
const_1: .double 3.0
const_2: .double 10.0
const_3: .double 2.0
const_4: .double 4.0
const_5: .double 17.0
const_one: .double 1.0
mem_VAL: .double 0.0
result_0: .double 0.0
result_1: .double 0.0
result_2: .double 0.0
result_3: .double 0.0
result_4: .double 0.0
result_5: .double 0.0
result_6: .double 0.0
result_7: .double 0.0
result_8: .double 0.0
result_9: .double 0.0
