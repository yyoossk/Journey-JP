"""v1.0.2 の 直し（v1.0.1 を 出したあとに とどいた バグ報告）。build.py の いちばん 最後（v101_fixes の まえ）に 呼ぶ。

  1. イワヤマトンネルの トレーナー戦で てもちを ひらいて もどると
     「SRC/MALLOC.C:183: SRC/DECOMPRESS.C:958: OUT OF MEMORY TRYING TO ALLOCATE 11312 BYTES」で 止まる
     わけ：ボックス 21 箱（v105_save）の 20・21 箱め（phys 19・20、3840 バイト）を ヒープの 頭
     （0x02019418〜0x0201A318）に おいて、ヒープ（gHeap）を 0x1C100 → 0x1B200 に けずった。
     たたかいの なかで てもちを ひらいて もどると、たたかいの 絵を もういちど 作るので ヒープを たくさん 使う。
     英語版でも のこりは 0x33C8 しか なく、11312（0x2C30）バイトの 展開の 入れ物が やっと 入る。
     日本語版は 0xF00 すくないので 0x24C8 しか なく、入らずに 止まる（洞窟の 背景で とくに 大きい）。
     EWRAM の ほかの 所は もう あいていない（0x0203DC00〜 は ビュー・22 箱め・キットで ほぼ うまっている）ので、
     → たたかいの はじめ（AllocateBattleResources 0x80E8F04）で、通信対戦の ときしか 使わない
       gLinkBattleSendBuffer・gLinkBattleRecvBuffer（0x1000 バイトずつ）を、通信対戦（BATTLE_TYPE_LINK）で
       ない ときは とらない（NULL のまま。FreeBattleResources の Free(NULL) は なにも しない）。
       たたかいの あいだの ヒープは 0x2020 バイト ふえて、英語版より 0x1120 バイト 多く のこる。
       この 2 つを 使うのは 通信の 送り・受け（PrepareBufferDataTransferLink と その タスク）だけで、
       どちらも BATTLE_TYPE_LINK の ときだけ うごく。

ほかの 番地を 動かさないように、足す プログラムは あきの 後ろ（AT。v101_fixes の AT の まえ）に 置く。
"""
import struct
from asm import assemble

AT = 0x1FFFE00
ALLOC_SITE = 0xE8FA6                # AllocateBattleResources の gLinkBattleSendBuffer・RecvBuffer を とる 所
ALLOC_SITE_END = 0xE8FC2
ORIG = bytes.fromhex('80202f494001c1f0dafa2e4b186080202e494001c1f0d3fa2d4b1860')
BATTLE_TYPE_FLAGS = 0x02002924
LINK_SEND = 0x02002BD4              # gLinkBattleSendBuffer
LINK_RECV = 0x02002BD0              # gLinkBattleRecvBuffer
ALLOC_ZEROED = 0x081AA565           # AllocZeroed_(size, location)
LOC59 = 0x084B405C                  # "src/battle_util2.c:59"
LOC60 = 0x084B4074                  # "src/battle_util2.c:60"
BATTLE_TYPE_LINK = 1 << 1


def stub_code():
    return assemble('''
        push {lr}
        ldr r3, =0x%X
        movs r0, #0
        str r0, [r3]
        ldr r3, =0x%X
        str r0, [r3]
        ldr r0, =0x%X
        ldr r0, [r0]
        movs r1, #%d
        tst r0, r1
        beq 9f
        movs r0, #0x80
        lsls r0, r0, #5
        ldr r1, =0x%X
        ldr r3, =0x%X
        bl 8f
        ldr r3, =0x%X
        str r0, [r3]
        movs r0, #0x80
        lsls r0, r0, #5
        ldr r1, =0x%X
        ldr r3, =0x%X
        bl 8f
        ldr r3, =0x%X
        str r0, [r3]
9:
        pop {r0}
        bx r0
8:
        bx r3
        .pool
    ''' % (LINK_SEND, LINK_RECV, BATTLE_TYPE_FLAGS, BATTLE_TYPE_LINK, LOC59, ALLOC_ZEROED, LINK_SEND,
           LOC60, ALLOC_ZEROED, LINK_RECV), AT)


def site_code():
    """28 バイト（0x80E8FA6〜）：ldr r3,[pc,#0xC]（=stub）; bl 0x80E8FB0（bx r3）; b 0x80E8FC2 ; nop ; bx r3 ; nop ; .word stub ; nop×5"""
    assert ALLOC_SITE % 4 == 2
    code = (struct.pack('<H', 0x4B03) + struct.pack('<HH', 0xF000, 0xF802) + struct.pack('<H', 0xE009) +
            struct.pack('<HHH', 0x46C0, 0x4718, 0x46C0) + struct.pack('<I', 0x08000000 + AT + 1) +
            struct.pack('<H', 0x46C0) * 5)
    assert len(code) == ALLOC_SITE_END - ALLOC_SITE, len(code)
    return code


def apply(d):
    """d：bytearray の ROM"""
    n = 0
    # 1. 通信対戦で ない ときは 通信の 入れ物を とらない
    assert bytes(d[ALLOC_SITE:ALLOC_SITE_END]) == ORIG, d[ALLOC_SITE:ALLOC_SITE_END].hex()
    assert struct.unpack_from('<I', d, 0xE9068)[0] == LOC59 and struct.unpack_from('<I', d, 0xE9070)[0] == LOC60
    assert struct.unpack_from('<II', d, 0xE906C) == (LINK_SEND, LOC60)
    assert struct.unpack_from('<I', d, 0xE9074)[0] == LINK_RECV
    assert struct.unpack_from('<I', d, 0xE9010)[0] == BATTLE_TYPE_FLAGS
    stub = stub_code()
    assert AT + len(stub) <= 0x1FFFF00
    assert set(d[AT:AT + len(stub)]) <= {0xFF} or set(d[AT:AT + len(stub)]) <= {0}, 'AT が あいていない'
    d[AT:AT + len(stub)] = stub
    d[ALLOC_SITE:ALLOC_SITE_END] = site_code()
    n += 1
    return n
