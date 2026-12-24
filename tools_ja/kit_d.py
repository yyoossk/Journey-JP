"""ファイアレッド改良パッチ v1.12.2 の機能を Journey 日本語版に入れる（kit_d）

  #10 フィールドで L＝てもち・R＝バッグ（キットの hk_field_lr.c と同じ動き。Journey に合わせて：）
      ・せってい「ボタン」が ふつう（SaveBlock2+0x13 が 0）の ときだけ
      ・L・R を「はなした とき」に 開く（押している あいだに A・B・SELECT・START・もう片方の L/R を
        押したら 開かない）。L＋SELECT（チートの 入力）・R＋START は いままでどおり
      ・R は ポケトレ（ポケモンレーダー）で ポケモンを とうろく していない ときだけ（とうろく している ときは
        いままでどおり R で さがす）。さがしている あいだ（フラグ 0x4A9）は L も R も 開かない
      ・開き方は STARTメニュー（ShowStartMenu 0x8294BC0）と 同じ（止める → 暗くする → タスクで 画面を かえる）。
        とじると STARTメニューは 出さずに そのまま フィールドへ（gFieldCallback＝FieldCB_ReturnToFieldNoScript
        を 入れる CB2 0x81C9358。バッグで どうぐを 使ったときと 同じ もどり方）
  #27 あいての HP も 数字で（kit_d の 後半）

  v1.0.4 の 関数・RAM（roms/journey_v104.gba で しらべた）
    ProcessPlayerFieldInput 0x8153F08。0x815402E（START の しらべ）の 前に フックを 入れる
    FieldGetPlayerInput 0x815373C（L＋SELECT・SELECT は はなしたとき・R＋START は Journey の もの）
"""
import os, re, struct, subprocess, tempfile

R = 0x08000000

# ---------------------------------------------------------------- C を アセンブリに


def compile_c(src):
    with tempfile.TemporaryDirectory() as t:
        c, s = os.path.join(t, 'a.c'), os.path.join(t, 'a.s')
        open(c, 'w').write(src)
        subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-Os', '-ffreestanding', '-fno-builtin',
                        '-fomit-frame-pointer', '-fno-jump-tables', '-fno-unwind-tables', '-fno-asynchronous-unwind-tables',
                        '-Wall', '-Werror', '-S', c, '-o', s], check=True)
        out = []
        for l in open(s).read().split('\n'):
            st = l.strip()
            if st.startswith('.section'):
                assert '.note.GNU-stack' in st, st        # .rodata などは 使えない
                continue
            if st.startswith(('.eabi_attribute', '.file', '.ident', '.addrsig', '.cpu', '.fpu')):
                continue
            out.append(l)
        return '\n'.join(out)


def symbols(src, off):
    with tempfile.TemporaryDirectory() as t:
        s, o, e = (os.path.join(t, n) for n in ('a.s', 'a.o', 'a.elf'))
        open(s, 'w').write('.syntax unified\n.thumb\n.text\n' + src + '\n')
        subprocess.run(['clang', '--target=armv4t-none-eabi', '-mthumb', '-c', s, '-o', o], check=True)
        subprocess.run(['ld.lld', '-Ttext=0x%X' % (R + off), '-e', '0', o, '-o', e], check=True, stderr=subprocess.DEVNULL)
        nm = subprocess.run(['llvm-nm', e], capture_output=True, text=True, check=True).stdout
        syms = {}
        for line in nm.split('\n'):
            m = re.match(r'([0-9a-f]+) [Tt] (\w+)$', line.strip())
            if m:
                syms[m.group(2)] = int(m.group(1), 16) - R
        return syms


def place(r, asm):
    off = r.add_code(asm)
    return off, symbols(asm, off)


C_COMMON = r'''
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef signed char s8; typedef signed short s16; typedef signed int s32;
#define F(ret, a, ...) ((ret (*)(__VA_ARGS__))(a))
'''

# ---------------------------------------------------------------- #10 L・R
LR_RAM = 0x0203FF80          # kit_d の 入れ物（EWRAM の 使っていない所。0x0203DC00 より 後ろ）：+0 armed +1 pending +4 frame

LR_C = C_COMMON + r'''
#define GMAIN       0x03006A18
#define HELD        (*(volatile u16 *)(GMAIN + 0x2C))
#define NEWK        (*(volatile u16 *)(GMAIN + 0x2E))
#define VBLANK      (*(volatile u32 *)(GMAIN + 0x20))
#define SB2         (*(u8 *volatile *)0x030054D8)
#define ARMED       (*(volatile u8 *)0x0203FF80)
#define PENDING     (*(volatile u8 *)0x0203FF81)
#define LASTF       (*(volatile u32 *)0x0203FF84)
#define AVATAR      ((volatile u8 *)0x02004928)
#define PARTY_COUNT (*(volatile u8 *)0x0203611C)
#define FADE_BYTE   (*(volatile u8 *)(0x02035828 + 0xF))
#define KEY_A 1
#define KEY_B 2
#define KEY_SELECT 4
#define KEY_START 8
#define KEY_DPAD 0xF0
#define KEY_R 0x100
#define KEY_L 0x200

#define VarGet            F(u16, 0x08138F95, u16)
#define FlagGet           F(u32, 0x081391F1, u16)
#define PlaySE            F(void, 0x08237D2D, u16)
#define GetDestCoords     F(void, 0x08160459, s16 *, s16 *)
#define MapGridBehavior   F(u32, 0x0816E979, s32, s32)
#define IsForcedMoveTile  F(u32, 0x081B2EA1, u32)
#define GetPlayerSpeed    F(u32, 0x080F527D, void)
#define HideMapPopUp      F(void, 0x081AA7B5, void)
#define IsLinkActive      F(u32, 0x081C8C09, void)
#define FreezeObjEvents   F(void, 0x0814D0C9, void)
#define PlayerStopLook    F(void, 0x08160065, void)
#define StopPlayerAvatar  F(void, 0x081605B1, void)
#define LockControls      F(void, 0x08227029, void)
#define MenuPrep          F(void, 0x0816B00D, void)
#define FadeScreen        F(void, 0x0816A8E9, u32, s32)
#define CreateTask        F(u8, 0x082727D5, void (*)(u8), u8)
#define DestroyTask       F(void, 0x082728BD, u8)
#define CleanupOverworld  F(void, 0x081C8B91, void)
#define SetMainCallback2  F(void, 0x081A79C5, void (*)(void))
#define InitPartyMenu     F(void, 0x082543E5, u32, u32, u32, u32, u32, u32, u32)
#define GoToBagMenu       F(void, 0x08249195, u32, u32, u32)
#define TASK_CHOOSE_MON   0x0825D145
#define CB2_RETURN_NOSCRIPT 0x081C9359
#define VAR_RADAR_SPECIES 0x40E5
#define FLAG_RADAR_SEARCH 0x4A9

void KdCB2Party(void) { InitPartyMenu(0, 0, 0, 0, 0, TASK_CHOOSE_MON, CB2_RETURN_NOSCRIPT); }
void KdCB2Bag(void)   { GoToBagMenu(0, 5, CB2_RETURN_NOSCRIPT); }

void KdTaskLR(u8 taskId)
{
    if (FADE_BYTE > 0x7F)
        return;
    CleanupOverworld();
    DestroyTask(taskId);
    SetMainCallback2(PENDING == 1 ? KdCB2Party : KdCB2Bag);
    PENDING = 0;
}

static int CanOpenNow(void)
{
    s16 x, y;
    u32 tts = AVATAR[5];
    if (tts == 2)
    {
        GetDestCoords(&x, &y);
        if (IsForcedMoveTile(MapGridBehavior(x, y) & 0xFF))
            return 0;
    }
    else if (tts != 0)
        return 0;
    if (GetPlayerSpeed() == 4)
        return 0;
    return 1;
}

/* ProcessPlayerFieldInput の START の しらべの 前で 毎フレーム よぶ。開いたら 1 */
int KdFieldLR(void)
{
    u16 held = HELD, nw = NEWK;
    u32 fr = VBLANK, gap = fr - LASTF;
    u8 armed = ARMED, pend = PENDING;
    LASTF = fr;
    if (gap == 0 || gap > 4)              /* ほかの 画面・スクリプトの あと：前の 押しは わすれる */
        armed = 0, pend = 0;
    if (SB2[0x13] != 0 || FlagGet(FLAG_RADAR_SEARCH))
    {
        ARMED = 0; PENDING = 0;
        return 0;
    }
    /* L */
    if (held & KEY_L)
    {
        if (nw & KEY_L)
            armed = (held & ~(KEY_L | KEY_DPAD)) ? (armed & ~1) : (armed | 1);
        else if (held & ~(KEY_L | KEY_DPAD))
            armed &= ~1;
    }
    else if (armed & 1)
    {
        armed &= ~1;
        if (PARTY_COUNT != 0)
            pend = 1;
    }
    /* R（ポケトレで とうろく している ときは さがす ほう） */
    if (held & KEY_R)
    {
        if (nw & KEY_R)
            armed = ((held & ~(KEY_R | KEY_DPAD)) || (VarGet(VAR_RADAR_SPECIES) & 0x3FFF)) ? (armed & ~2) : (armed | 2);
        else if (held & ~(KEY_R | KEY_DPAD))
            armed &= ~2;
    }
    else if (armed & 2)
    {
        armed &= ~2;
        pend = 2;
    }
    if (pend && (held & ~KEY_DPAD))       /* はなしたあと 開くまでに ほかの ボタン */
        pend = 0;
    ARMED = armed;
    PENDING = pend;
    if (!pend || !CanOpenNow())
        return 0;
    ARMED = 0;
    PlaySE(6);   /* SE_WIN_OPEN */
    HideMapPopUp();
    if (!IsLinkActive())
    {
        FreezeObjEvents();
        PlayerStopLook();
        StopPlayerAvatar();
    }
    LockControls();
    MenuPrep();
    FadeScreen(1, -2);
    CreateTask(KdTaskLR, 0);
    return 1;
}
'''

LR_HOOK = r'''
    .align 2
    .thumb_func
    .global KdHookLR
KdHookLR:
    push {r2, lr}
    bl KdFieldLR
    pop {r2, r3}
    cmp r0, #0
    bne 1f
    lsls r1, r2, #0x1d
    bmi 2f
    adds r3, #2
2:  bx r3
1:  ldr r3, =0x0815405D
    bx r3
    .ltorg
'''


def patch_lr(r):
    # 0x815402E: lsls r3,r2,#0x1d ; bpl 0x8154034（START を 押したか）
    off, syms = place(r, compile_c(LR_C) + '\n' + LR_HOOK)
    r.long_bl(0x15402E, syms['KdHookLR'], expect=bytes.fromhex('5307 00d5'.replace(' ', '')))
    # まわりが 思った とおりか（START の 先・もどり先）
    assert bytes(r.src[0x154032:0x154036]) == bytes.fromhex('3ee15306'), r.src[0x154032:0x154036].hex()
    assert bytes(r.src[0x15405C:0x15405E]) == bytes.fromhex('0120')
    return 1


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_lr(r)
    return n
