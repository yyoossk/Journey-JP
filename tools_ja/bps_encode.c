/* BPS パッチを作る（bps_encode 元の ROM 改造後の ROM 出力.bps）。
 * 元の ROM と同じデータは SourceRead / SourceCopy で、改造後の ROM の中でくり返すデータは TargetCopy で、
 * それ以外は TargetRead で書く。元の ROM の CRC32 がパッチに入るので、ほかの ROM には当てられない。
 * 照合は 12 バイトのハッシュの鎖（元の ROM 全体＋改造後の ROM の書いた所まで）で、いちばん長い一致を選ぶ。 */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#ifndef KEY
#define KEY 6
#endif
#define HBITS 24
#ifndef CHAIN
#define CHAIN 256
#endif
#ifndef MINLEN
#define MINLEN 7
#endif
#define GOOD (1 << 16)

static uint32_t crc_tab[256];
static void crc_init(void) {
    for (uint32_t i = 0; i < 256; i++) {
        uint32_t c = i;
        for (int k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320u ^ (c >> 1) : c >> 1;
        crc_tab[i] = c;
    }
}
static uint32_t crc32(const uint8_t *p, size_t n) {
    uint32_t c = 0xFFFFFFFFu;
    while (n--) c = crc_tab[(c ^ *p++) & 0xFF] ^ (c >> 8);
    return c ^ 0xFFFFFFFFu;
}

static uint8_t *readall(const char *path, size_t *len) {
    FILE *f = fopen(path, "rb");
    if (!f) { perror(path); exit(1); }
    fseek(f, 0, SEEK_END);
    *len = (size_t)ftell(f);
    fseek(f, 0, SEEK_SET);
    uint8_t *b = malloc(*len + 16);
    if (fread(b, 1, *len, f) != *len) { perror(path); exit(1); }
    memset(b + *len, 0, 16);
    fclose(f);
    return b;
}

static uint8_t *out;
static size_t olen, ocap;
static void put(uint8_t v) {
    if (olen == ocap) { ocap = ocap ? ocap * 2 : 1 << 20; out = realloc(out, ocap); }
    out[olen++] = v;
}
static void num(uint64_t d) {
    for (;;) {
        uint8_t x = d & 0x7F;
        d >>= 7;
        if (!d) { put(0x80 | x); return; }
        put(x);
        d--;
    }
}
static void snum(int64_t d) { num(((uint64_t)(d < 0 ? -d : d) << 1) | (d < 0)); }

static inline uint32_t hkey(const uint8_t *p) {
    uint64_t a, b;
    memcpy(&a, p, 8);
#if KEY < 8
    a &= (1ull << (8 * KEY)) - 1;
#endif
    b = a * 0x9E3779B97F4A7C15ull;
#if KEY > 8
    uint32_t c;
    memcpy(&c, p + 8, 4);
#if KEY < 12
    c &= (1u << (8 * (KEY - 8))) - 1;
#endif
    b ^= (uint64_t)c * 0xC2B2AE3D27D4EB4Full;
#endif
    return (uint32_t)(b >> (64 - HBITS));
}

/* 位置の番号：元の ROM は 0..slen-1、改造後の ROM は slen+i */
static int32_t *head, *next;
static size_t slen, tlen;
static uint8_t *src, *tgt;

static inline const uint8_t *at(int64_t id) { return id < (int64_t)slen ? src + id : tgt + (id - slen); }
static inline void insert(int64_t id) {
    uint32_t h = hkey(at(id));
    next[id] = head[h];
    head[h] = (int32_t)id;
}

int main(int argc, char **argv) {
    if (argc != 4) { fprintf(stderr, "使い方: bps_encode 元.gba 改造後.gba 出力.bps\n"); return 2; }
    crc_init();
    src = readall(argv[1], &slen);
    tgt = readall(argv[2], &tlen);
    head = malloc(sizeof(int32_t) << HBITS);
    memset(head, 0xFF, sizeof(int32_t) << HBITS);
    next = malloc(sizeof(int32_t) * (slen + tlen));
    for (size_t i = 0; i + KEY <= slen; i++) insert((int64_t)i);

    const char magic[] = "BPS1";
    for (int i = 0; i < 4; i++) put((uint8_t)magic[i]);
    num(slen);
    num(tlen);
    num(0);

    int64_t srel = 0, trel = 0;
    size_t pos = 0, lit = 0, ins = 0; /* ins：改造後の ROM のハッシュに入れた所 */
    uint64_t st[4] = {0};             /* 種類ごとのバイト数 */
    while (pos < tlen) {
        /* SourceRead：同じ位置 */
        size_t best = 0, n;
        int type = 0;
        int64_t bid = 0;
        if (pos < slen) {
            size_t lim = (slen < tlen ? slen : tlen) - pos;
            for (n = 0; n < lim && src[pos + n] == tgt[pos + n]; n++);
            best = n;
        }
        if (best < GOOD && pos + KEY <= tlen) {
            int c = 0;
            for (int32_t id = head[hkey(tgt + pos)]; id >= 0 && c < CHAIN; id = next[id], c++) {
                const uint8_t *p = at(id);
                size_t lim = tlen - pos;
                if (id < (int64_t)slen && slen - id < lim) lim = slen - id;
                if (best >= lim || p[best] != tgt[pos + best]) continue;
                for (n = 0; n < lim && p[n] == tgt[pos + n]; n++);
                /* 同じ長さなら SourceRead > SourceCopy > TargetCopy の順に安いほう */
                if (n > best + 2 || (n > best && !(type == 0 && best))) {
                    best = n;
                    bid = id;
                    type = id < (int64_t)slen ? 2 : 3;
                }
                if (best >= GOOD) break;
            }
        }
        if (best >= MINLEN) {
            if (lit) {
                num(((uint64_t)(lit - 1) << 2) | 1);
                for (size_t i = pos - lit; i < pos; i++) put(tgt[i]);
                st[1] += lit;
                lit = 0;
            }
            num(((uint64_t)(best - 1) << 2) | type);
            if (type == 2) { snum(bid - srel); srel = bid + best; }
            if (type == 3) { int64_t o = bid - slen; snum(o - trel); trel = o + best; }
            st[type] += best;
            pos += best;
        } else {
            pos++;
            lit++;
        }
        /* 書いた所までをハッシュに入れる（TargetCopy の元。長いくり返しは 4 バイトおき） */
        for (; ins < pos && ins + KEY <= tlen; ins++) {
            if (pos - ins > 4096 && (ins & 3)) continue;
            insert((int64_t)(slen + ins));
        }
    }
    if (lit) {
        num(((uint64_t)(lit - 1) << 2) | 1);
        for (size_t i = tlen - lit; i < tlen; i++) put(tgt[i]);
        st[1] += lit;
    }
    uint32_t cs = crc32(src, slen), ct = crc32(tgt, tlen);
    for (int i = 0; i < 4; i++) put((uint8_t)(cs >> (8 * i)));
    for (int i = 0; i < 4; i++) put((uint8_t)(ct >> (8 * i)));
    uint32_t cp = crc32(out, olen);
    for (int i = 0; i < 4; i++) put((uint8_t)(cp >> (8 * i)));

    FILE *f = fopen(argv[3], "wb");
    if (!f || fwrite(out, 1, olen, f) != olen) { perror(argv[3]); return 1; }
    fclose(f);
    printf("SourceRead %llu  SourceCopy %llu  TargetCopy %llu  TargetRead %llu バイト  元 CRC32 %08X  後 CRC32 %08X  パッチ %zu バイト\n",
           (unsigned long long)st[0], (unsigned long long)st[2], (unsigned long long)st[3],
           (unsigned long long)st[1], cs, ct, olen);
    return 0;
}
