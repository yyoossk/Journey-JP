/* v1.0.5 の「PC のボックス 21 箱」を v1.0.4 の日本語版に足す（tools_ja/v105_save.py が clang でコンパイルして置く）

   ボックスの中のポケモンだけ 64 バイトに詰めて持つ（v1.0.5 は 68 バイト。ここでは RAM と保存の場所に合わせて 64）。
   手持ち・あずかりや・たたかいなど ほかの所は いままでどおり 80 バイト（BoxPokemon）。
   詰めるときに落とすもの（Journey では使わない）：コンテストの値 6 つ・リボン（チャンピオン以外）・ダークポケモンの印・
   ニックネームの 11・12 文字め・使っていないビット・チェックサム（ほどくときに計算しなおす）。

   箱を見る所（GetBoxedMonPtr など、ポインタをわたす所）には「ビュー」（1 箱 30 匹を 80 バイトでほどいたもの）を 2 つ
   用意して、そこを指すポインタをわたす。ビューは 書きかえられたかもしれないときだけ、追い出すとき・保存のときに詰めなおす。

   置き場所
     箱の番号は 0〜13・15〜21（14 は「てもち」の印として ほかのプログラムが使っているので あける）。
     置き場所の番号 phys = 番号 < 14 ? 番号 : 番号 - 1（0〜20）
     phys 0〜16 ：gPokemonStoragePtr（もとの PokemonStorage の所）+ 0x270 から 1920 バイトずつ
                （+0 いまの箱、+4 名前 22×9、+0xCA かべがみ 22、+0xE0 合体のポケモン 4×100。ここまで 0x81F0 バイトを 5〜13 区画に保存）
     phys 17    ：SaveBlock1 + 0x1D8C（ひみつきちの所。Journey では使わない。SaveBlock1 といっしょに保存される）
     phys 18    ：EWRAM 0x0203EF80（保存は 31 区画）
     phys 19・20：EWRAM 0x02019418（ヒープの頭を 3840 バイトけずった所。保存は 30 区画）
     ビュー     ：EWRAM 0x0203DC00・0x0203E560、管理 0x0203EEC0
*/
typedef unsigned int u32;
typedef int s32;
typedef unsigned short u16;
typedef short s16;
typedef unsigned char u8;
typedef signed char s8;

#define TOTAL_BOXES 21
#define IN_BOX 30
#define MON_SIZE 80
#define PACKED 64
#define BOX_PACKED (IN_BOX * PACKED)
#define BOX_VIEW (IN_BOX * MON_SIZE)

#define STORAGE_PTR (*(u8 **)0x030054E0)
#define SB1_PTR (*(u8 **)0x030054DC)
#define VIEW_BASE ((u8 *)0x0203DC00)
#define META ((struct Meta *)0x0203EEC0)
#define BOX18 ((u8 *)0x0203EF80)
#define BOX19 ((u8 *)0x02019418)

#define OFF_NAMES 4
#define OFF_WALL 0xCA
#define OFF_FUSION 0xE0
#define OFF_BOXES 0x270
#define PARTY_ID 14
#define NUM_IDS 22
#define VALID(b) ((b) < NUM_IDS && (b) != PARTY_ID)
#define MAGIC 0x56313242

struct Meta {
    u32 magic;
    s8 box[2];        /* ビューに入っている箱の番号（-1 なし） */
    u8 dirty[2];
    u8 last;          /* さいごに使ったビュー */
    u8 pad[3];
    u8 *viewBase;     /* = VIEW_BASE（SetBoxMonData の「PC の中か」の確かめ用） */
    u8 *viewBase4;    /* = VIEW_BASE - 4（IsFromPC の確かめ用） */
    u8 temp[MON_SIZE];   /* 1 匹だけ ほどく所 */
    u8 dummy[MON_SIZE];  /* 14 番（てもち）・ない箱：中身のあるタマゴのふりをする（書いても すてる） */
};

static const u8 sSubstructOffsets[4][24] = {
    {0, 0, 0, 0, 0, 0, 1, 1, 2, 3, 2, 3, 1, 1, 2, 3, 2, 3, 1, 1, 2, 3, 2, 3},
    {1, 1, 2, 3, 2, 3, 0, 0, 0, 0, 0, 0, 2, 3, 1, 1, 3, 2, 2, 3, 1, 1, 3, 2},
    {2, 3, 1, 1, 3, 2, 2, 3, 1, 1, 3, 2, 0, 0, 0, 0, 0, 0, 3, 2, 3, 2, 1, 1},
    {3, 2, 3, 2, 1, 1, 3, 2, 3, 2, 1, 1, 3, 2, 3, 2, 1, 1, 0, 0, 0, 0, 0, 0},
};

/* 残す所：{substruct, ビットの始め, 長さ}（substruct の 96 ビットを 小さい方から数える） */
static const u8 sKeep[][3] = {
    {0, 0, 26},              /* species 11・tera 5・heldItem 10 */
    {0, 32, 21},             /* experience */
    {0, 64, 16},             /* ppBonuses・friendship */
    {0, 80, 6},              /* pokeball */
    {1, 0, 32},              /* move1・evo1・move2・evo2 */
    {1, 32, 11},             /* move3 */
    {1, 48, 11},             /* move4 */
    {1, 62, 34},             /* hyperTrained HP/Atk・pp1〜4（とその上の hyperTrained） */
    {2, 0, 48},              /* EV 6 つ */
    {3, 0, 64},              /* pokerus・metLocation・metLevel など・IV・isEgg・gigantamax */
    {3, 79, 1},              /* championRibbon */
    {3, 93, 2},              /* abilityNum */
};
/* 合計 26+21+16+6+32+11+11+34+48+64+1+2 = 272 ビット = 34 バイト。modernFatefulEncounter（3,95）は 頭の +0x1E の bit15（unused_1E）へ */

static u32 mod24(u32 a)
{
    /* 256 ≡ 16 (mod 24) なので バイトごとに たたむ（割り算を使わない） */
    u32 x = (a & 0xFF) + 16 * (((a >> 8) & 0xFF) + ((a >> 16) & 0xFF) + (a >> 24));
    x = (x & 0xFF) + 16 * (x >> 8);
    x = (x & 0xFF) + 16 * (x >> 8);
    x -= 24 * ((x * 2731) >> 16);
    if (x >= 24) x -= 24;
    return x;
}

static void check_init(void);
static u32 getbit(const u8 *b, u32 i) { return (b[i >> 3] >> (i & 7)) & 1; }
static void setbit(u8 *b, u32 i, u32 v)
{
    if (v) b[i >> 3] |= (u8)(1 << (i & 7));
    else b[i >> 3] &= (u8)~(1 << (i & 7));
}

/* pos ビットめから n ビット（n <= 24）を読む・書く（4 バイトずつ。書くときは まわりのビットは そのまま） */
static u32 rdbits(const u8 *b, u32 pos, u32 n)
{
    const u8 *q = b + (pos >> 3);
    u32 w = q[0] | (q[1] << 8) | (q[2] << 16) | ((u32)q[3] << 24);
    return (w >> (pos & 7)) & ((1u << n) - 1);
}
static void wrbits(u8 *b, u32 pos, u32 n, u32 v)
{
    u8 *q = b + (pos >> 3);
    u32 sh = pos & 7, m = ((1u << n) - 1) << sh;
    u32 w = q[0] | (q[1] << 8) | (q[2] << 16) | ((u32)q[3] << 24);
    w = (w & ~m) | ((v << sh) & m);
    q[0] = (u8)w; q[1] = (u8)(w >> 8); q[2] = (u8)(w >> 16); q[3] = (u8)(w >> 24);
}
static void copybits(u8 *d, u32 dpos, const u8 *s, u32 spos, u32 n)
{
    while (n) {
        u32 k = n > 24 ? 24 : n;
        wrbits(d, dpos, k, rdbits(s, spos, k));
        d += 0; dpos += k; spos += k; n -= k;
    }
}

static void copy(u8 *d, const u8 *s, u32 n) { while (n--) *d++ = *s++; }
static void fill(u8 *d, u8 v, u32 n) { while (n--) *d++ = v; }

/* 80 バイト → 64 バイト */
void Box21_Pack(const u8 *mon, u8 *out)
{
    u32 subw[13];
    u8 *sub = (u8 *)subw;
    u32 key, p, i, j, k, pos;
    const u32 *src = (const u32 *)(mon + 0x20);
    p = *(const u32 *)mon;
    key = p ^ *(const u32 *)(mon + 4);
    for (i = 0; i < 4; i++) {
        u32 at = sSubstructOffsets[i][mod24(p)];
        for (j = 0; j < 3; j++)
            ((u32 *)(sub + 12 * i))[j] = src[at * 3 + j] ^ key;
    }
    copy(out, mon, 0x1C);
    out[0x1C] = mon[0x1E];
    out[0x1D] = (mon[0x1F] & 0x7F) | (getbit(sub + 36, 95) << 7);
    subw[12] = 0;
    fill(out + 0x1E, 0, 34);
    pos = 0;
    for (k = 0; k < sizeof(sKeep) / sizeof(sKeep[0]); k++) {
        copybits(out + 0x1E, pos, sub + 12 * sKeep[k][0], sKeep[k][1], sKeep[k][2]);
        pos += sKeep[k][2];
    }
}

/* 64 バイト → 80 バイト（チェックサムを計算して かぎで まぜる） */
void Box21_Unpack(const u8 *in, u8 *mon)
{
    u32 subw[13];
    u8 *sub = (u8 *)subw;
    u32 key, p, i, j, k, pos, sum;
    u32 *dst = (u32 *)(mon + 0x20);
    fill(sub, 0, 52);
    pos = 0;
    for (k = 0; k < sizeof(sKeep) / sizeof(sKeep[0]); k++) {
        copybits(sub + 12 * sKeep[k][0], sKeep[k][1], in + 0x1E, pos, sKeep[k][2]);
        pos += sKeep[k][2];
    }
    setbit(sub + 36, 95, in[0x1D] >> 7);
    copy(mon, in, 0x1C);
    mon[0x1E] = in[0x1C];
    mon[0x1F] = in[0x1D] & 0x7F;
    p = *(const u32 *)mon;
    key = p ^ *(const u32 *)(mon + 4);
    sum = 0;
    for (i = 0; i < 12; i++) {
        u32 w = ((u32 *)sub)[i];
        sum += w + (w >> 16);
    }
    *(u16 *)(mon + 0x1C) = (u16)sum;
    for (i = 0; i < 4; i++) {
        u32 at = sSubstructOffsets[i][mod24(p)];
        for (j = 0; j < 3; j++)
            dst[at * 3 + j] = ((u32 *)(sub + 12 * i))[j] ^ key;
    }
}

/* 詰めた箱の場所（番号 id） */
u8 *Box21_Packed(u32 id)
{
    u32 box = id < PARTY_ID ? id : id - 1;
    if (box < 17) return STORAGE_PTR + OFF_BOXES + box * BOX_PACKED;
    if (box == 17) return SB1_PTR + 0x1D8C;
    if (box == 18) return BOX18;
    return BOX19 + (box - 19) * BOX_PACKED;
}

static void flush_view(u32 v)
{
    struct Meta *m = META;
    u32 i;
    if (m->box[v] >= 0 && VALID((u32)m->box[v]) && m->dirty[v]) {
        u8 *dst = Box21_Packed(m->box[v]);
        u8 *src = VIEW_BASE + v * BOX_VIEW;
        for (i = 0; i < IN_BOX; i++)
            Box21_Pack(src + i * MON_SIZE, dst + i * PACKED);
    }
    m->dirty[v] = 0;
}

/* 書きかえたビューを詰めなおす（保存の前に呼ぶ） */
void Box21_Flush(void)
{
    check_init();
    flush_view(0);
    flush_view(1);
}

/* ビューを空にする（読みこみ・新しいゲームのあと。詰めなおさない） */
void Box21_Invalidate(void)
{
    struct Meta *m = META;
    m->magic = MAGIC;
    m->box[0] = m->box[1] = -1;
    m->dirty[0] = m->dirty[1] = 0;
    m->last = 0;
    m->viewBase = VIEW_BASE;
    m->viewBase4 = VIEW_BASE - 4;
}

static void check_init(void)
{
    if (META->magic != MAGIC) Box21_Invalidate();
}

static s32 find_view(u32 box)
{
    struct Meta *m = META;
    if (m->box[0] == (s8)box) return 0;
    if (m->box[1] == (s8)box) return 1;
    return -1;
}

/* 箱 box の 30 匹をほどいたビュー（dirty なら 書きかえられるかもしれない印をつける） */
u8 *Box21_View(u32 box, u32 dirty)
{
    struct Meta *m = META;
    s32 v;
    u32 i;
    check_init();
    v = find_view(box);
    if (v < 0) {
        v = m->last ^ 1;
        flush_view(v);
        {
            u8 *src = Box21_Packed(box);
            u8 *dst = VIEW_BASE + v * BOX_VIEW;
            for (i = 0; i < IN_BOX; i++)
                Box21_Unpack(src + i * PACKED, dst + i * MON_SIZE);
        }
        m->box[v] = box;
        m->dirty[v] = 0;
    }
    m->last = v;
    if (dirty) m->dirty[v] = 1;
    return VIEW_BASE + v * BOX_VIEW;
}

/* 1 匹を読むだけ（ビューにあればそこ、なければ 1 匹だけほどいた写し） */
u8 *Box21_MonRO(u32 box, u32 pos)
{
    s32 v;
    check_init();
    v = find_view(box);
    if (v >= 0) return VIEW_BASE + v * BOX_VIEW + pos * MON_SIZE;
    Box21_Unpack(Box21_Packed(box) + pos * PACKED, META->temp);
    return META->temp;
}

/* 1 匹を書きかえるときのポインタ（箱をビューに入れる） */
u8 *Box21_MonRW(u32 box, u32 pos)
{
    return Box21_View(box, 1) + pos * MON_SIZE;
}

/* 1 匹があるか（種族あり）を ほどかずに見る：頭の +0x13 の hasSpecies（bit1） */
u32 Box21_HasSpecies(u32 box, u32 pos)
{
    s32 v;
    check_init();
    v = find_view(box);
    const u8 *p = v >= 0 ? VIEW_BASE + v * BOX_VIEW + pos * MON_SIZE : Box21_Packed(box) + pos * PACKED;
    return (p[0x13] >> 1) & 1;
}

/* ---------------------------------------------------------------- 14 番・ない箱のための ダミー */
static u8 *dummy_mon(void)
{
    u8 packed[PACKED];
    fill(packed, 0, PACKED);
    packed[0x13] = 0x06;                 /* hasSpecies・isEgg */
    setbit(packed + 0x1E, 0, 1);         /* species = 1 */
    setbit(packed + 0x1E, 205 + 62, 1);  /* substruct3 の isEgg */
    Box21_Unpack(packed, META->dummy);
    return META->dummy;
}

/* (PokemonStorage の頭からの) ずれ off → ポケモンの所（v1.0.4 の「4 + 箱×2400 + 場所×80」の計算の結果を 置きかえる） */
u8 *Box21_FromOff(u32 off)
{
    /* off = 4 + 箱×2400 + 場所×80 + k（k は -4〜75。あとで 4 を足す書き方もある）。結果 = ビュー + (off % 2400) - 4 */
    u32 b = 0, rem = off;
    while (rem >= BOX_VIEW && b < 64) { rem -= BOX_VIEW; b++; __asm__("" : "+r"(rem)); }
    if (!VALID(b)) {
        while (rem >= 4 + MON_SIZE) { rem -= MON_SIZE; __asm__("" : "+r"(rem)); }
        return dummy_mon() + rem - 4;
    }
    return Box21_View(b, 1) + rem - 4;
}

/* ---------------------------------------------------------------- v1.0.4 の関数の かわり */
extern u32 GetBoxMonData3(void *mon, s32 req, void *dst);
extern void SetBoxMonData(void *mon, s32 req, const void *val);
extern void ZeroBoxMonData(void *mon);
extern void BoxMonToMon(void *src, void *dst);
extern void *Memcpy(void *dst, const void *src, u32 n);

static u8 *ro(u32 b, u32 p) { return Box21_MonRO(b, p); }
static u8 *rw(u32 b, u32 p) { return Box21_MonRW(b, p); }
#define OKBP(b, p) (VALID(b) && (p) < IN_BOX)

u8 *GetBoxedMonPtr(u32 b, u32 p)
{
    b &= 0xFF; p &= 0xFF;
    if (!OKBP(b, p)) return dummy_mon();      /* 14 番・ない箱：中身のあるタマゴ（書いても すてる） */
    return rw(b, p);
}

u32 GetBoxMonDataAt(u32 b, u32 p, s32 req)
{
    b &= 0xFF; p &= 0xFF;
    if (!OKBP(b, p)) return 0;
    return GetBoxMonData3(ro(b, p), req, 0);
}

void SetBoxMonDataAt(u32 b, u32 p, s32 req, const void *val)
{
    b &= 0xFF; p &= 0xFF;
    if (OKBP(b, p)) SetBoxMonData(rw(b, p), req, val);
}

u32 GetCurrentBoxMonData(u32 p, s32 req)
{
    return GetBoxMonDataAt(STORAGE_PTR[0], p, req);
}

void SetCurrentBoxMonData(u32 p, s32 req, const void *val)
{
    SetBoxMonDataAt(STORAGE_PTR[0], p, req, val);
}

u32 GetAndCopyBoxMonDataAt(u32 b, u32 p, s32 req, void *dst)
{
    b &= 0xFF; p &= 0xFF;
    if (!OKBP(b, p)) return 0;
    return GetBoxMonData3(ro(b, p), req, dst);
}

void SetBoxMonAt(u32 b, u32 p, const void *src)
{
    b &= 0xFF; p &= 0xFF;
    if (OKBP(b, p)) copy(rw(b, p), src, MON_SIZE);
}

void ZeroBoxMonAt(u32 b, u32 p)
{
    b &= 0xFF; p &= 0xFF;
    if (OKBP(b, p)) ZeroBoxMonData(rw(b, p));
}

void BoxMonAtToMon(u32 b, u32 p, void *dst)
{
    b &= 0xFF; p &= 0xFF;
    if (OKBP(b, p)) BoxMonToMon(ro(b, p), dst);
}

u8 *GetBoxNamePtr(u32 b)
{
    b &= 0xFF;
    if (b >= NUM_IDS) return 0;
    return STORAGE_PTR + OFF_NAMES + 9 * b;
}

u32 CountMonsInBox(u32 b)
{
    u32 p, n = 0;
    b &= 0xFF;
    if (!VALID(b)) return 0;
    for (p = 0; p < IN_BOX; p++)
        if (GetBoxMonData3(ro(b, p), 0x12, 0)) n++;
    return n;
}

s32 GetFirstFreeBoxSpot(u32 b)
{
    u32 p;
    b &= 0xFF;
    if (!VALID(b)) return -1;
    for (p = 0; p < IN_BOX; p++)
        if (!GetBoxMonData3(ro(b, p), 0x12, 0)) return p;
    return -1;
}

u32 CheckFreePokemonStorageSpace(void)
{
    u32 b, p;
    for (b = 0; b < NUM_IDS; b++) {
        if (!VALID(b)) continue;
        for (p = 0; p < IN_BOX; p++)
            if (!GetBoxMonData3(ro(b, p), 5, 0)) return 1;
    }
    return 0;
}

u32 CheckBoxMonSanityAt(u32 b, u32 p)
{
    u8 *m;
    b &= 0xFF; p &= 0xFF;
    if (!OKBP(b, p)) return 0;
    m = ro(b, p);
    if (!GetBoxMonData3(m, 5, 0)) return 0;
    if (GetBoxMonData3(m, 6, 0)) return 0;
    return GetBoxMonData3(m, 4, 0) == 0;
}

u32 CountStorageNonEggMons(void)
{
    u32 b, p, n = 0;
    for (b = 0; b < NUM_IDS; b++) {
        if (!VALID(b)) continue;
        for (p = 0; p < IN_BOX; p++) {
            u8 *m = ro(b, p);
            if (GetBoxMonData3(m, 5, 0) && !GetBoxMonData3(m, 6, 0)) n++;
        }
    }
    return n;
}

u32 AnyStorageMonWithMove(u32 move)
{
    u16 moves[2];
    u32 b, p;
    moves[0] = (u16)move;
    moves[1] = 0x35F;
    for (b = 0; b < NUM_IDS; b++) {
        if (!VALID(b)) continue;
        for (p = 0; p < IN_BOX; p++) {
            u8 *m = ro(b, p);
            if (GetBoxMonData3(m, 5, 0) && !GetBoxMonData3(m, 6, 0) && GetBoxMonData3(m, 0x57, moves)) return 1;
        }
    }
    return 0;
}

/* Journey（0x81FF480）：変数の 箱（0x0200482C）・場所（0x0200482A）のポケモンを dst へ移して 箱からは消す */
void TakeChosenBoxMon(void *dst)
{
    u32 b = *(u8 *)0x0200482C, p = *(u8 *)0x0200482A;
    u8 *m;
    if (!OKBP(b, p)) return;
    m = rw(b, p);
    BoxMonToMon(m, dst);
    ZeroBoxMonData(m);
}

/* ---------------------------------------------------------------- 保存・読みこみ */
extern u32 HandleSavingData(u32 type);
extern u32 LoadGameSaveOrig(u32 type);
extern u32 TryWriteSpecialSaveSector(u32 sector, const u8 *src);
extern u32 ReadFlash(u32 sector, u32 offset, void *dst, u32 size);
#define SAVE_BUFFER ((u8 *)0x020378B4)

u32 Box21_SaveWrap(u32 type)
{
    u32 r;
    Box21_Flush();
    r = HandleSavingData(type);
    TryWriteSpecialSaveSector(30, BOX19);   /* phys 19・20（3840 バイト） */
    TryWriteSpecialSaveSector(31, BOX18);   /* phys 18（1920 バイト） */
    return r;
}

static void read_special(u32 sector, u8 *dst, u32 n)
{
    ReadFlash(sector, 0, SAVE_BUFFER, 0x1000);
    if (*(u32 *)SAVE_BUFFER == 0xB39D) copy(dst, SAVE_BUFFER + 4, n);
    else fill(dst, 0, n);
}

/* v1.0.1 までは kit_d の あいての HP の 数字の 入れ物（0x0203F600〜0x0203F83F）が BOX18 の 27〜30 ばんめ
   （0x0203F600〜0x0203F6FF）に 重なっていて、たたかう たびに 絵の データが 書かれていた（ボックス19 に へんな ポケモン）。
   そのまま セーブされた ものを 読みこんだ ときに 空に する。ことばの 番号（+0x12）が 1〜7 で ない ものは
   ほんとうの ポケモンでは ない（空の 所は ぜんぶ 0） */
static void repair_box18(void)
{
    u32 i, k;
    for (i = 26; i < IN_BOX; i++) {
        u8 *m = BOX18 + i * PACKED;
        u32 nz = 0;
        for (k = 0; k < PACKED; k++) nz |= m[k];
        if (nz && (m[0x12] < 1 || m[0x12] > 7)) fill(m, 0, PACKED);
    }
}

u32 Box21_LoadWrap(u32 type)
{
    u32 r = LoadGameSaveOrig(type);
    if ((type & 0xFF) == 0) {
        read_special(30, BOX19, 2 * BOX_PACKED);
        read_special(31, BOX18, BOX_PACKED);
        repair_box18();
    }
    Box21_Invalidate();
    return r;
}

/* ---- 箱を えらぶ画面：となりの箱（14 は とばす） */
extern u32 GetCurrentBoxId(void);
u32 Box21_Next(u32 b)
{
    b = (b & 0xFF) + 1;
    if (b == PARTY_ID) b++;
    if (b >= NUM_IDS) b = 0;
    return b;
}
u32 Box21_Prev(u32 b)
{
    b &= 0xFF;
    if (b == 0 || b >= NUM_IDS) return NUM_IDS - 1;
    b--;
    if (b == PARTY_ID) b--;
    return b;
}
u32 Box21_NextCur(void) { return Box21_Next(GetCurrentBoxId()); }
u32 Box21_PrevCur(void) { return Box21_Prev(GetCurrentBoxId()); }

/* 0x8261BB8 SetUpScrollToBox：右回り・左回りの近いほうへ 動かす（21 箱なので 10 こまで右） */
void SetUpScrollToBox(u32 target)
{
    u8 *s = *(u8 **)0x0203C2EC;
    u32 cur = GetCurrentBoxId(), i, n = 0;
    s32 dir = 1, speed = 12;
    target &= 0xFF;
    if (target != cur) {
        i = cur;
        do {
            i = Box21_Next(i);
            n++;
            __asm__("" : "+r"(n));
        } while (i != target && n < NUM_IDS);
        if (n > 9) { dir = -1; speed = -12; }      /* v1.0.5 と同じ（9 こまで右・12 ずつ・16 回） */
    }
    *(s16 *)(s + 0x218) = speed;
    *(s16 *)(s + 0x21A) = 0x10;
    s[0x516] = target;
    s[0x517] = (u8)dir;
    s[0x515] = 0;
}

/* ---- 箱を えらぶ画面（あずける・ジャンプ）：v1.0.4 は 5×3 の立方体（4×4 タイル）に 14 箱。
   21 箱を 6×4（3×3 タイル、24 ドット）に ならべる。立方体の絵は もとの 16 タイルから 24×24 を切りだして
   BG1 の あいている タイル 0x60〜0x68 に置く（開くたびに作る） */
#define CH_COLS 6
#define CH_TILE 0x60
#define CH_X0 10
#define CH_Y0 6
static u32 id2cell(u32 id) { return id < PARTY_ID ? id : id - 1; }
static u32 cell2id(u32 c) { return c < PARTY_ID ? c : c + 1; }
static u32 cell_row(u32 c, u32 *col)
{
    u32 r = 0;
    while (c >= CH_COLS) { c -= CH_COLS; r++; __asm__("" : "+r"(c)); }
    *col = c;
    return r;
}
u32 Box21_ChooserX(u32 id) { u32 col; cell_row(id2cell(id & 0xFF), &col); return 92 + col * 24; }
u32 Box21_ChooserY(u32 id) { u32 col; return 60 + cell_row(id2cell(id & 0xFF), &col) * 24; }

static u16 *chooser_map(void) { return (u16 *)(*(u8 **)0x0203C2EC + 0x2AD0); }

void Box21_ChooserDraw(void)
{
    const u8 *src = (const u8 *)0x06008000;
    u32 out[9 * 8];
    u32 c, i, k, j, x, y;
    u16 *map = chooser_map();
    for (i = 0; i < 9 * 8; i++) out[i] = 0;
    for (y = 0; y < 24; y++) {
        for (x = 0; x < 24; x++) {
            u32 sx = x + 4, sy = y + 4;
            u32 t = 0x2F + (sy >> 3) * 4 + (sx >> 3);
            u32 b = src[t * 32 + (sy & 7) * 4 + ((sx & 7) >> 1)];
            u32 px = (sx & 1) ? (b >> 4) : (b & 15);
            u32 nt = (y >> 3) * 3 + (x >> 3);
            out[nt * 8 + (y & 7)] |= px << ((x & 7) * 4);
        }
    }
    {
        u32 *dst = (u32 *)(0x06008000 + CH_TILE * 32);
        for (i = 0; i < 9 * 8; i++) dst[i] = out[i];
    }
    for (c = 0; c < TOTAL_BOXES; c++) {
        u32 col, row = cell_row(c, &col);
        for (k = 0; k < 3; k++)
            for (j = 0; j < 3; j++)
                map[CH_X0 + col * 3 + j + (CH_Y0 + row * 3 + k) * 32] = CH_TILE + k * 3 + j;
    }
}

void Box21_ChooserClear(void)
{
    u32 c, k, j;
    u16 *map = chooser_map();
    for (c = 0; c < TOTAL_BOXES; c++) {
        u32 col, row = cell_row(c, &col);
        for (k = 0; k < 3; k++)
            for (j = 0; j < 3; j++)
                map[CH_X0 + col * 3 + j + (CH_Y0 + row * 3 + k) * 32] = 0;
    }
}

/* 0x8266340：カーソルを うごかす（dx, dy）。横は その行の中で回る、たては 行を回って 列を つめる */
extern void ChooserUpdate(void);
void Box21_ChooserMove(s32 dx, s32 dy)
{
    u8 *ch = *(u8 **)(0x0203C2EC + 0xC);
    u32 col, row = cell_row(id2cell(ch[0x10]), &col);
    u32 nrows = (TOTAL_BOXES + CH_COLS - 1) / CH_COLS;
    u32 len;
    dx = (s8)dx; dy = (s8)dy;
    if (dy) {
        row = dy > 0 ? (row + 1 >= nrows ? 0 : row + 1) : (row == 0 ? nrows - 1 : row - 1);
        len = TOTAL_BOXES - row * CH_COLS;
        if (len > CH_COLS) len = CH_COLS;
        if (col >= len) col = len - 1;
    } else {
        len = TOTAL_BOXES - row * CH_COLS;
        if (len > CH_COLS) len = CH_COLS;
        if (dx > 0) col = col + 1 >= len ? 0 : col + 1;
        else if (dx < 0) col = col == 0 ? len - 1 : col - 1;
    }
    ch[0x10] = cell2id(row * CH_COLS + col);
    ChooserUpdate();
}

/* 0x81E8C4C：ボックスが ぜんぶ うまっているか（1 = いっぱい） */
u32 Box21_BoxesFull(void)
{
    u32 b, p;
    for (b = 0; b < NUM_IDS; b++) {
        if (!VALID(b)) continue;
        for (p = 0; p < IN_BOX; p++)
            if (!GetBoxMonData3(ro(b, p), 0x12, 0)) return 0;
    }
    return 1;
}
/* 0x81EBD34：てもちと ボックスが ぜんぶ うまっているか */
extern u32 CalculatePlayerPartyCount(void);
u32 Box21_PartyAndBoxesFull(void)
{
    u32 i, n = CalculatePlayerPartyCount() & 0xFF;
    for (i = 0; i < n; i++)
        if (!GetBoxMonData3((u8 *)0x02036130 + 100 * i, 0x12, 0)) return 0;
    return Box21_BoxesFull();
}
