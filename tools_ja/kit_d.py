"""ファイアレッド改良パッチ v1.12.2 の機能を Journey 日本語版に入れる（kit_d）

  #10 フィールドで L＝てもち・R＝バッグ（キットの hk_field_lr.c と同じ動き。Journey に合わせて：）
      ・せってい「ボタン」が ふつう（SaveBlock2+0x13 が 0）の ときだけ
      ・L・R を「はなした とき」に 開く（押している あいだに A・SELECT・START・もう片方の L/R を
        押したら 開かない。方向キー・B（はしる）は かまわない）。L＋SELECT（チートの 入力）・R＋START は いままでどおり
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
#define KEY_DPAD 0xF2        /* direction keys and B (running) do not cancel */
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


# ---------------------------------------------------------------- #27 あいての HP の 数字
# Journey の あいての HP の わく（64x32 の スプライト 2 まい、BW ふう）：0〜11 行 名前・レベル、14〜21 行 白い 矢じるし
# （HP バーは べつの スプライトで 上に のる）、22〜25 行 こい色（2）、26 行 ふち（3）、27〜31 行 すけ。
# こちらの わく と 同じ 形に、22〜29 行を こい色の 帯、30 行を ふち に のばし（右はしは こちらの わくの 左はしを
# 左右 はんてんした ななめ）、23〜29 行に 「HP/さいだい」を 右よせで 書く（字も こちらの わくの 字を うつしたもの）。
# わくの 絵は ROM の まま。たたかいで わくの 絵が 読みこまれる たびに（27 行目が すけて いたら）その場で 帯を 足す。
#   ・あいての HP バーの スプライトの コールバック（sHealthbarSpriteTemplates[1]・[3] の 0x8088EDD）を
#     KdFoeBarCB に かえて、毎フレーム もとの コールバックの あとで 書く（数・わくが かわった ときだけ）
#   ・MoveBattleBar（0x808A540）の 終わり（0x808A5E6）で、HP バーが へっている／ふえている とちゅうの 値を おぼえる
#     （とちゅうは その値、おわったら old − received を gBattleMons の HP が そうなるまで。datahpupdate は すこし あと）。
#     ふだんは gBattleMons（0x2002D4C、0x8C バイトずつ）の HP・さいだい HP。シングルでは あいての battleBars に
#     そのあと けいけんちの 値が 入る（Journey の UpdateHealthboxAttribute）ので、battleBars は とちゅうしか 見ない
FOE_BUF = 0x0203F700          # 数字を 組み立てる 入れ物（576 バイト。0x0203F700〜0x0203F940。0x0203F700 より 前は boxes21.c の BOX18（ボックスの phys 18）なので つかわない）
FOE_RAM = 0x0203FF90          # +b*8：+0 かいた HP +2 かいた さいだい +4 とちゅうの 値 +6（1＝バーが うごいている、2〜120＝おわって gBattleMons を まつ）
HB_TEMPLATES = 0x52E890       # sHealthbarSpriteTemplates（0x18 バイトずつ、+0x14 が コールバック）
HB_CB = 0x08088EDD            # SpriteCB_HealthBar

FONT = {   # こちらの わくの HP の 字（白 1。かげ 3 は 右・下・右下 に つける）。4 はば × 7 行
    '0': '.##. #..# #..# #..# #..# #..# .##.',
    '1': '..#. .##. ..#. ..#. ..#. ..#. .###',
    '2': '.##. #..# ...# ..#. .#.. #... ####',
    '3': '.##. #..# ...# .##. ...# #..# .##.',
    '4': '.##. #.#. #.#. #.#. #.#. #### ..#.',
    '5': '#### #... #... ###. ...# #..# .##.',
    '6': '.##. #..# #... ###. #..# #..# .##.',
    '7': '#### ...# ...# ..#. ..#. .#.. .#..',
    '8': '.##. #..# #..# .##. #..# #..# .##.',
    '9': '.##. #..# #..# .### ...# #..# .##.',
    '/': '...# ..#. ..#. .#.. .#.. #... #...',
}


def font_words():
    out = []
    for ch in '0123456789/':
        w = 0
        for y, row in enumerate(FONT[ch].split()):
            for x, c in enumerate(row):
                if c == '#':
                    w |= 1 << (y * 4 + x)
        out.append(w)
    return out


FOE_C = C_COMMON + r'''
#define GSPRITES   0x02039FF0
#define SPR16(i, o) (*(volatile u16 *)(GSPRITES + 0x44 * (i) + (o)))
#define POSITIONS  ((volatile u8 *)0x02002B4C)
#define BARS       (*(u8 *volatile *)(*(u8 *volatile *)0x02002B98 + 0xC))
#define FOE(b)     ((volatile s16 *)(0x0203FF90 + 8 * (b)))
#define BMON16(b, o) (*(volatile u16 *)(0x02002D4C + 0x8C * (b) + (o)))   /* gBattleMons: +0x2A hp, +0x2E maxHP */
#define FONTW      ((const u32 *)FONT_ADDR)
#define HealthBarCB F(void, 0x08088EDD, volatile u8 *)

static volatile u16 *PixPtr(u32 tl, u32 tr, u32 x, u32 y, u32 *shift)
{
    u32 t = (x < 64 ? tl : tr) + (y >> 3) * 8 + ((x & 63) >> 3);
    u32 a = 0x06010000 + t * 32 + (y & 7) * 4 + ((x & 7) >> 1);
    *shift = (a & 1) * 8 + (x & 1) * 4;
    return (volatile u16 *)(a & ~1);
}

static u32 GetPix(u32 tl, u32 tr, u32 x, u32 y)
{
    u32 sh;
    volatile u16 *p = PixPtr(tl, tr, x, y, &sh);
    return (*p >> sh) & 0xF;
}

/* rows 23-31 of both halves are built in an EWRAM buffer and copied to VRAM at the end in one go
   (drawing pixel by pixel in VRAM takes a large part of a frame and shows half-drawn numbers) */
#define BUF ((volatile u8 *)0x0203F700)     /* 16 tile columns x 9 rows x 4 bytes */

static volatile u8 *BufByte(u32 x, u32 y)
{
    return BUF + ((x >> 3) * 9 + (y - 23)) * 4 + ((x & 7) >> 1);
}

static void BufSet(u32 x, u32 y, u32 c)
{
    volatile u8 *p = BufByte(x, y);
    if (x & 1)
        *p = (*p & 0x0F) | (c << 4);
    else
        *p = (*p & 0xF0) | c;
}

static void BufLoad(u32 tl, u32 tr)
{
    u32 c, r;
    for (c = 0; c < 16; c++)
    {
        u32 t = (c < 8 ? tl : tr) + (c & 7);
        volatile u32 *d = (volatile u32 *)(BUF + c * 36);
        d[0] = *(volatile u32 *)(0x06010000 + (t + 16) * 32 + 7 * 4);
        for (r = 0; r < 8; r++)
            d[1 + r] = *(volatile u32 *)(0x06010000 + (t + 24) * 32 + r * 4);
    }
}

static void BufStore(u32 tl, u32 tr)
{
    u32 c, r;
    for (c = 0; c < 16; c++)
    {
        u32 t = (c < 8 ? tl : tr) + (c & 7);
        volatile u32 *d = (volatile u32 *)(BUF + c * 36);
        *(volatile u32 *)(0x06010000 + (t + 16) * 32 + 7 * 4) = d[0];
        for (r = 0; r < 8; r++)
            *(volatile u32 *)(0x06010000 + (t + 24) * 32 + r * 4) = d[1 + r];
    }
}

/* band right end: the "7 3 6" of rows 24-29 starts at x 103 on row 24, one more to the right on each row
   (the left end of our own healthbox, mirrored) */
#define BAND_X24 103
#define TEXT_END 99      /* right end of the text (shadow column) */

static u32 BufGet(u32 x, u32 y)
{
    u32 b = *BufByte(x, y);
    return (x & 1) ? (b >> 4) : (b & 0xF);
}

/* the status icon (x 8-17, rows 16-30, drawn into the healthbox by the game) is kept as it is:
   a column of it has something other than transparent (0) / band (2) on row 28 */
static u32 IsIconColumn(u32 x)
{
    u32 c;
    if (x < 8 || x >= 18)
        return 0;
    c = BufGet(x, 28);
    return c != 0 && c != 2;
}

static void PatchBand(void)
{
    u32 x, y;
    for (x = 0; x < 128; x++)
    {
        if (IsIconColumn(x))
            continue;
        for (y = 24; y < 30; y++)
        {
            u32 a = BAND_X24 + (y - 24);
            BufSet(x, y, x < a ? 2 : x == a ? 7 : x == a + 1 ? 3 : x == a + 2 ? 6 : 0);
        }
        BufSet(x, 30, x < BAND_X24 + 7 ? 3 : x == BAND_X24 + 7 ? 6 : 0);
    }
}

static u32 White(u32 g, s32 x, s32 y)
{
    if (x < 0 || x > 3 || y < 0 || y > 6)
        return 0;
    return (FONTW[g] >> (y * 4 + x)) & 1;
}

static u32 Digits(u8 *out, u32 v)
{
    u8 t[6];
    u32 n = 0, k = 0, q;
    do { q = (v * 0xCCCD) >> 19; t[n++] = v - q * 10; v = q; } while (v && n < 5);   /* v < 10000 */
    while (n) out[k++] = t[--n];
    return k;
}

static void DrawNumbers(s32 hp, s32 max)
{
    u8 ch[12];
    u32 n, i, x, y;
    n = Digits(ch, hp);
    ch[n++] = 10;
    n += Digits(ch + n, max);
    for (y = 23; y < 30; y++)
        for (x = 40; x <= TEXT_END; x++)
            BufSet(x, y, 2);
    for (i = 0; i < n; i++)
    {
        u32 x0 = TEXT_END + 1 - 5 * (n - i);
        for (y = 0; y < 7; y++)
            for (x = 0; x < 5; x++)
            {
                u32 c = White(ch[i], x, y) ? 1
                      : (White(ch[i], x - 1, y) || White(ch[i], x, y - 1) || White(ch[i], x - 1, y - 1)) ? 3 : 0;
                if (c)
                    BufSet(x0 + x, 23 + y, c);
            }
    }
}

void KdFoeBarRecord(u32 battler, s32 value, u32 whichBar)
{
    volatile s16 *f;
    volatile u8 *bar;
    s32 v;
    if (whichBar != 0 || battler >= 4 || !(POSITIONS[battler] & 1))
        return;
    f = FOE(battler);
    if (value != -1)
    {
        f[2] = value;
        f[3] = 1;                         /* the bar is moving: show this value */
    }
    else if (f[3] == 1)
    {
        /* finished: keep the final value until gBattleMons gets it (datahpupdate comes a little later) */
        bar = BARS + 0x14 * battler;
        v = *(volatile s32 *)(bar + 8) - *(volatile s32 *)(bar + 12);
        if (v < 0) v = 0;
        if (v > *(volatile s32 *)(bar + 4)) v = *(volatile s32 *)(bar + 4);
        f[2] = v;
        f[3] = 120;
    }
}

void KdFoeBarCB(volatile u8 *sprite)
{
    u32 hb, hr, battler, tl, tr, x, newBox = 0;
    s32 max, hp;
    volatile s16 *f;

    HealthBarCB(sprite);
    hb = *(volatile u16 *)(sprite + 0x2E + 10);       /* data[5]: healthbox */
    if (hb >= 64)
        return;
    battler = SPR16(hb, 0x2E + 12);                   /* healthbox data[6]: battler */
    if (battler >= 4 || !(POSITIONS[battler] & 1))
        return;
    if ((SPR16(hb, 0) >> 14) != 1 || (SPR16(hb, 2) >> 14) != 3)    /* 64x32 */
        return;
    hr = SPR16(hb, 6);                                /* oam.affineParam: the right half */
    if (hr >= 64)
        return;
    tl = SPR16(hb, 4) & 0x3FF;
    tr = SPR16(hr, 4) & 0x3FF;
    f = FOE(battler);
    /* the band is missing somewhere (healthbox graphics loaded, or the status icon drawn / erased):
       add it again, but only on a healthbox of the expected shape */
    for (x = 0; x <= 100; x += 4)
        if (GetPix(tl, tr, x, 28) == 0)
            newBox = 1;
    if (newBox)
    {
        if (GetPix(tl, tr, 0, 22) != 2 || GetPix(tl, tr, 60, 22) != 2 || GetPix(tl, tr, 60, 21) != 4)
            return;
    }
    else if (GetPix(tl, tr, 0, 28) != 2)
        return;
    hp = BMON16(battler, 0x2A);
    max = BMON16(battler, 0x2E);
    if (max <= 0)
        return;
    if (f[3] == 1)
        hp = f[2];
    else if (f[3] >= 2)
    {
        if (hp == f[2] || f[3] == 2)
            f[3] = 0;
        else
        {
            f[3]--;
            hp = f[2];
        }
    }
    if (hp < 0) hp = 0;
    if (hp > max) hp = max;
    if (max > 9999) max = 9999;
    if (!newBox && f[0] == hp && f[1] == max)
        return;
    BufLoad(tl, tr);
    if (newBox)
        PatchBand();
    DrawNumbers(hp, max);
    BufStore(tl, tr);
    f[0] = hp;
    f[1] = max;
}
'''

FOE_HOOK = r'''
    .align 2
    .thumb_func
    .global KdHookBar
KdHookBar:
    push {lr}
    movs r0, r7
    mov r1, r8
    mov r2, r10
    bl KdFoeBarRecord
    pop {r3}
    mov r0, r8
    add sp, #0x20
    bx r3
'''


def patch_foe_hp(r, alloc_raw, tw):
    font = alloc_raw(tw, b''.join(struct.pack('<I', w) for w in font_words()))
    src = compile_c(FOE_C.replace('FONT_ADDR', '0x%08X' % (R + font))) + '\n' + FOE_HOOK
    off, syms = place(r, src)
    # MoveBattleBar の 終わり：mov r0,r8 ; add sp,#0x20（このあと pop {r4-r7}）
    r.long_bl(0x08A5E6, syms['KdHookBar'], expect=bytes.fromhex('404608b0'))
    assert bytes(r.src[0x08A5EA:0x08A5EC]) == bytes.fromhex('f0bc')
    # ダブルの あいての わくの 位置（sBattlerHealthboxCoords 0x8567D20：[シングル・ダブル][位置][x, y]、
    # 0x80F9958 で x+32・y+16）。わくが 30 行目まで のびて 1 つめの 帯の 下が 2 つめの 名前に つくので、
    # 1 つめを 3 上（y 0 → −3）、2 つめを 1 下（26 → 27）に して あいだを 3 ドット あける
    coords = 0x567D30
    assert struct.unpack_from('<8h', r.src, coords) == (128, 56, 0, 0, 128, 82, 0, 26)
    r.put(coords + 6, struct.pack('<h', -3), struct.pack('<h', 0))
    r.put(coords + 14, struct.pack('<h', 27), struct.pack('<h', 26))
    # HP バーの スプライトは わくとは べつの 位置の 表（0x8567DE0：[シングル・ダブル][位置][x, y]、
    # SpriteCB_HealthBar 0x80FA7E8 で x+16・y+4、pos2 だけ わくから うつす）で 置かれるので、同じだけ うごかす
    # （うごかさないと 1 つめの バーが 白い 帯の 3 下・2 つめが 1 上に ずれる）
    bars = 0x567DF0
    assert struct.unpack_from('<8h', r.src, bars) == (164, 66, 28, 10, 164, 92, 28, 36)
    r.put(bars + 6, struct.pack('<h', 10 - 3), struct.pack('<h', 10))
    r.put(bars + 14, struct.pack('<h', 36 + 1), struct.pack('<h', 36))
    # あいての HP バーの テンプレート（位置 1・3）の コールバック
    for i in (1, 3):
        a = HB_TEMPLATES + 0x18 * i
        assert struct.unpack_from('<HH', r.src, a) == (0xD704 + i, 0xD704)
        r.put(a + 0x14, struct.pack('<I', R + syms['KdFoeBarCB'] + 1), struct.pack('<I', HB_CB))
    return 1


def patch(r, enc, alloc_raw, tw):
    n = 0
    n += patch_lr(r)
    n += patch_foe_hp(r, alloc_raw, tw)
    return n
