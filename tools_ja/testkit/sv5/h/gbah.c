// 画面なしの GBA テスト用の道具（mGBA の libmgba を使う）
// 標準入力から1行ずつ命令を受けて実行し、結果を1行ずつ返す。
//   rom <パス>            ROM を読みこんでリセット（sav <パス> を先に送るとセーブデータを使う）
//   sav <パス>            セーブデータのファイル（rom より前に）
//   run <フレーム数>       そのまま進める
//   hold <キー,...>        キーを押しっぱなしにする（none で離す）
//   press <キー,...> [押すフレーム] [離したあとのフレーム]   押して離す（初期値 4 / 12）
//   shot <png>            画面写真
//   r8|r16|r32 <アドレス>  メモリを読む（16進）
//   w8|w16|w32 <アドレス> <値>
//   dump <アドレス> <長さ> <ファイル>   メモリをファイルへ
//   poke <アドレス> <ファイル>          ファイルの中身をメモリへ
//   ss <ファイル> / ls <ファイル>       ステートの保存・読みこみ
//   reg <番号>            CPU レジスタ（15 = PC）
//   frame                 今のフレーム数
//   call <関数> [r0 r1 r2 r3]  関数を呼んで、戻ったら r0 を出す（レジスタは元にもどす）
//   bp <場所> <命令の数> <ファイル>  命令を1つずつ進め、その場所に来たら r0-r3・lr をファイルへ
//   watch <先頭> <終わり>   その範囲への書きこみを記録（watch 0 0 でやめる）
//   wlog <ファイル>       記録（PC 書いた場所 値）をファイルへ出して消す
//   rwatch <ファイル>     ファイルの区間（1 行に「先頭 終わり」の 16 進、0x08000000 の形）の ROM を読んだら記録
//                         （CPU の読みこみ・DMA・BIOS の展開。0x08/0x0A/0x0C の写しも。命令の読みこみは入らない）
//   rlog <ファイル>       読んだ記録（PC 読んだ場所 大きさ）を出して消す。OK のあとに記録の数
//   quit
// キー：A B SELECT START RIGHT LEFT UP DOWN R L
#include <mgba/core/core.h>
#include <mgba/core/serialize.h>
#include <mgba/core/config.h>
#include <mgba-util/vfs.h>
#include <mgba-util/png-io.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <fcntl.h>
#include <stdarg.h>
#include <mgba/core/log.h>
#include <mgba/internal/arm/arm.h>
#include <mgba/internal/arm/isa-inlines.h>

static uint32_t wlo, whi;
static long climit = 200000000;
static FILE* wtmp;
static void (*o8)(struct ARMCore*, uint32_t, int8_t, int*);
static void (*o16)(struct ARMCore*, uint32_t, int16_t, int*);
static void (*o32)(struct ARMCore*, uint32_t, int32_t, int*);
static uint32_t (*oMul)(struct ARMCore*, uint32_t, int, enum LSMDirection, int*);
static void wrec(struct ARMCore* c, uint32_t a, uint32_t v) {
	if (a >= wlo && a < whi && wtmp) {
		fprintf(wtmp, "%08X %08X %X", c->gprs[ARM_PC] - (c->executionMode == MODE_THUMB ? 4 : 8), a, v);
		for (int i = 0; i < 15; ++i) fprintf(wtmp, " %08X", c->gprs[i]);
		fputc('\n', wtmp);
	}
}
static void w8(struct ARMCore* c, uint32_t a, int8_t v, int* cc) { wrec(c, a, (uint8_t) v); o8(c, a, v, cc); }
static void w16(struct ARMCore* c, uint32_t a, int16_t v, int* cc) { wrec(c, a, (uint16_t) v); o16(c, a, v, cc); }
static void w32(struct ARMCore* c, uint32_t a, int32_t v, int* cc) { wrec(c, a, (uint32_t) v); o32(c, a, v, cc); }
static uint32_t wMul(struct ARMCore* c, uint32_t a, int mask, enum LSMDirection d, int* cc) {
	if (a + 64 >= wlo && a < whi + 64 && wtmp) {
		fprintf(wtmp, "%08X %08X stm", c->gprs[ARM_PC] - (c->executionMode == MODE_THUMB ? 4 : 8), a);
		for (int i = 0; i < 15; ++i) fprintf(wtmp, " %08X", c->gprs[i]);
		fputc('\n', wtmp);
	}
	return oMul(c, a, mask, d, cc);
}

static uint8_t* rbits;
static FILE* rtmp;
static long rcount;
static uint32_t (*l8)(struct ARMCore*, uint32_t, int*);
static uint32_t (*l16)(struct ARMCore*, uint32_t, int*);
static uint32_t (*l32)(struct ARMCore*, uint32_t, int*);
static uint32_t (*lMul)(struct ARMCore*, uint32_t, int, enum LSMDirection, int*);
static void rrec(struct ARMCore* c, uint32_t a, int n) {
	if (!rbits || (a >> 24) < 8 || (a >> 24) > 0xD) return;
	uint32_t o = a & 0x01FFFFFF;
	for (int i = 0; i < n; ++i) {
		uint32_t x = o + i;
		if (x < 0x2000000 && (rbits[x >> 3] >> (x & 7) & 1)) {
			if (rcount < 20000 && rtmp) fprintf(rtmp, "%08X %08X %d\n", c->gprs[ARM_PC] - (c->executionMode == MODE_THUMB ? 4 : 8), a, n);
			++rcount;
			return;
		}
	}
}
static uint32_t r8f(struct ARMCore* c, uint32_t a, int* cc) { rrec(c, a, 1); return l8(c, a, cc); }
static uint32_t r16f(struct ARMCore* c, uint32_t a, int* cc) { rrec(c, a & ~1, 2); return l16(c, a, cc); }
static uint32_t r32f(struct ARMCore* c, uint32_t a, int* cc) { rrec(c, a & ~3, 4); return l32(c, a, cc); }
static uint32_t rMul(struct ARMCore* c, uint32_t a, int mask, enum LSMDirection d, int* cc) {
	int n = __builtin_popcount(mask & 0xFFFF) * 4;
	rrec(c, d == LSM_DB || d == LSM_DA ? (a & ~3) - n + 4 : a & ~3, n);
	return lMul(c, a, mask, d, cc);
}

static void quietLog(struct mLogger* l, int c, enum mLogLevel lv, const char* f, va_list a) {
	(void) l; (void) c; (void) lv; (void) f; (void) a;
}
static struct mLogger quiet = { .log = quietLog };

static struct mCore* core;
static color_t* vbuf;
static unsigned W, H;
static uint32_t held;
static unsigned long frames;
static char savpath[1024];

static uint32_t keys(const char* s) {
	static const char* names[] = { "A", "B", "SELECT", "START", "RIGHT", "LEFT", "UP", "DOWN", "R", "L" };
	uint32_t k = 0;
	char buf[256];
	strncpy(buf, s, sizeof(buf) - 1);
	buf[sizeof(buf) - 1] = 0;
	for (char* t = strtok(buf, ",+"); t; t = strtok(NULL, ",+")) {
		for (int i = 0; i < 10; ++i) {
			if (!strcasecmp(t, names[i])) k |= 1u << i;
		}
	}
	return k;
}

static void step(int n) {
	for (int i = 0; i < n; ++i) {
		core->setKeys(core, held);
		core->runFrame(core);
		++frames;
	}
}

static int shot(const char* path) {
	struct VFile* vf = VFileOpen(path, O_CREAT | O_TRUNC | O_WRONLY);
	if (!vf) return 0;
	png_structp png = PNGWriteOpen(vf);
	png_infop info = PNGWriteHeader(png, W, H);
	int ok = PNGWritePixels(png, W, H, W, vbuf);
	PNGWriteClose(png, info);
	vf->close(vf);
	return ok;
}

static uint32_t rd(int sz, uint32_t a) {
	if (sz == 1) return core->rawRead8(core, a, -1);
	if (sz == 2) return core->rawRead16(core, a, -1);
	return core->rawRead32(core, a, -1);
}

static void wr(int sz, uint32_t a, uint32_t v) {
	if (sz == 1) core->rawWrite8(core, a, -1, v);
	else if (sz == 2) core->rawWrite16(core, a, -1, v);
	else core->rawWrite32(core, a, -1, v);
}

int main(void) {
	char line[2048];
	setvbuf(stdout, NULL, _IOLBF, 0);
	mLogSetDefaultLogger(&quiet);
	while (fgets(line, sizeof(line), stdin)) {
		char cmd[32] = "", a1[1024] = "", a2[1024] = "", a3[1024] = "";
		int n = sscanf(line, "%31s %1023s %1023s %1023s", cmd, a1, a2, a3);
		if (n <= 0) continue;
		if (!strcmp(cmd, "quit")) break;
		if (!strcmp(cmd, "sav")) { strcpy(savpath, a1); puts("OK"); continue; }
		if (!strcmp(cmd, "rom")) {
			core = mCoreFind(a1);
			if (!core || !core->init(core)) { puts("ERR core"); continue; }
			mCoreInitConfig(core, NULL);
			core->desiredVideoDimensions(core, &W, &H);
			vbuf = malloc(W * H * sizeof(color_t));
			core->setVideoBuffer(core, vbuf, W);
			if (!mCoreLoadFile(core, a1)) { puts("ERR load"); continue; }
			if (savpath[0]) {
				struct VFile* sv = VFileOpen(savpath, O_CREAT | O_RDWR);
				if (sv) core->loadSave(core, sv);
			}
			core->reset(core);
			frames = 0;
			puts("OK");
			continue;
		}
		if (!core) { puts("ERR norom"); continue; }
		if (!strcmp(cmd, "run")) { step(atoi(a1)); printf("OK %lu\n", frames); }
		else if (!strcmp(cmd, "hold")) { held = keys(a1); puts("OK"); }
		else if (!strcmp(cmd, "press")) {
			int on = n >= 3 ? atoi(a2) : 4, off = n >= 4 ? atoi(a3) : 12;
			uint32_t old = held;
			held = old | keys(a1); step(on);
			held = old; step(off);
			printf("OK %lu\n", frames);
		}
		else if (!strcmp(cmd, "shot")) puts(shot(a1) ? "OK" : "ERR");
		else if (!strcmp(cmd, "r8") || !strcmp(cmd, "r16") || !strcmp(cmd, "r32")) {
			int sz = cmd[1] == '8' ? 1 : cmd[1] == '1' ? 2 : 4;
			printf("OK %X\n", rd(sz, strtoul(a1, NULL, 16)));
		}
		else if (!strcmp(cmd, "w8") || !strcmp(cmd, "w16") || !strcmp(cmd, "w32")) {
			int sz = cmd[1] == '8' ? 1 : cmd[1] == '1' ? 2 : 4;
			wr(sz, strtoul(a1, NULL, 16), strtoul(a2, NULL, 16));
			puts("OK");
		}
		else if (!strcmp(cmd, "dump")) {
			uint32_t a = strtoul(a1, NULL, 16), len = strtoul(a2, NULL, 16);
			FILE* f = fopen(a3, "wb");
			if (!f) { puts("ERR"); continue; }
			for (uint32_t i = 0; i < len; ++i) fputc(core->rawRead8(core, a + i, -1), f);
			fclose(f);
			puts("OK");
		}
		else if (!strcmp(cmd, "poke")) {
			uint32_t a = strtoul(a1, NULL, 16);
			FILE* f = fopen(a2, "rb");
			if (!f) { puts("ERR"); continue; }
			int c; uint32_t i = 0;
			while ((c = fgetc(f)) != EOF) core->rawWrite8(core, a + i++, -1, c);
			fclose(f);
			printf("OK %X\n", i);
		}
		else if (!strcmp(cmd, "ss") || !strcmp(cmd, "ls")) {
			int save = cmd[0] == 's';
			struct VFile* vf = VFileOpen(a1, save ? (O_CREAT | O_TRUNC | O_RDWR) : O_RDONLY);
			if (!vf) { puts("ERR"); continue; }
			bool ok = save ? mCoreSaveStateNamed(core, vf, SAVESTATE_SAVEDATA | SAVESTATE_RTC)
			               : mCoreLoadStateNamed(core, vf, SAVESTATE_SAVEDATA | SAVESTATE_RTC);
			vf->close(vf);
			puts(ok ? "OK" : "ERR");
		}
		else if (!strcmp(cmd, "reg")) {
			int32_t v = 0;
			char name[8];
			snprintf(name, sizeof(name), "r%d", atoi(a1));
			if (atoi(a1) == 15) strcpy(name, "pc");
			if (core->readRegister && core->readRegister(core, name, &v)) printf("OK %X\n", (uint32_t) v);
			else puts("ERR");
		}
		else if (!strcmp(cmd, "climit")) { climit = strtol(a1, 0, 0); puts("OK"); }
		else if (!strcmp(cmd, "call")) {
			struct ARMCore* c = core->cpu;
			int32_t save[16]; memcpy(save, c->gprs, sizeof(save));
			union PSR cpsr = c->cpsr;
			const uint32_t SENT = 0x03007FE0;   /* ここに戻ってきたら終わり */
			char* rest = line + strlen(cmd) + 1;
			uint32_t fn = strtoul(a1, 0, 16);
			uint32_t args[4] = {0};
			char* p = rest; strtoul(p, &p, 16);
			for (int i = 0; i < 4; ++i) { char* q = p; uint32_t v = strtoul(p, &p, 16); if (p == q) break; args[i] = v; }
			for (int i = 0; i < 4; ++i) c->gprs[i] = args[i];
			c->gprs[ARM_LR] = SENT | 1;
			c->cpsr.i = 1;
			_ARMSetMode(c, MODE_THUMB);
			c->gprs[ARM_PC] = fn & ~1;
			ThumbWritePC(c);
			long n = 0;
			while (_ARMPCAddress(c) != SENT && n < climit) { core->step(core); ++n; }
			uint32_t r0 = c->gprs[0];
			memcpy(c->gprs, save, sizeof(save));
			c->cpsr = cpsr;
			_ARMSetMode(c, cpsr.t ? MODE_THUMB : MODE_ARM);
			if (cpsr.t) ThumbWritePC(c); else ARMWritePC(c);
			printf("OK %X %ld\n", r0, n);
		}
		else if (!strcmp(cmd, "until")) {
			struct ARMCore* c = core->cpu;
			uint32_t at = strtoul(a1, 0, 16) & ~1; long n = strtol(a2, 0, 0), i;
			for (i = 0; i < n && _ARMPCAddress(c) != at; ++i) core->step(core);
			printf("OK %ld\n", i < n ? i : -1);
		}
		else if (!strcmp(cmd, "trap")) {
			struct ARMCore* c = core->cpu;
			long n = strtol(a1, 0, 0), i; uint32_t ring[256]; int rp = 0; long hit = -1;
			for (i = 0; i < n; ++i) {
				uint32_t pc = _ARMPCAddress(c);
				ring[rp++ & 255] = pc | (c->cpsr.t ? 1 : 0);
				int ok = (pc < 0x4000) || (pc >= 0xFFFFFF00) || (pc >= 0x01FFFFF0 && pc < 0x02040000) || (pc >= 0x02FFFFF0 && pc < 0x03008000) || (pc >= 0x07FFFFF0 && pc < 0x0A000000);
				if (!ok) { hit = i; break; }
				core->step(core);
			}
			FILE* f = fopen(a2, "w");
			for (int k = 0; k < 256; ++k) fprintf(f, "%08X\n", ring[(rp + k) & 255]);
			fprintf(f, "R %08X %08X %08X %08X %08X %08X %08X %08X LR %08X SP %08X\n", c->gprs[0], c->gprs[1], c->gprs[2], c->gprs[3], c->gprs[4], c->gprs[5], c->gprs[6], c->gprs[7], c->gprs[14], c->gprs[13]);
			fclose(f);
			printf("OK %ld\n", hit);
		}
		else if (!strcmp(cmd, "bp")) {
			struct ARMCore* c = core->cpu;
			uint32_t at = strtoul(a1, 0, 16) & ~1;
			long n = strtol(a2, 0, 0), hits = 0;
			FILE* f = fopen(a3, "w");
			for (long i = 0; i < n; ++i) {
				if (_ARMPCAddress(c) == at) {
					fprintf(f, "%08X %08X %08X %08X LR %08X\n", c->gprs[0], c->gprs[1], c->gprs[2], c->gprs[3], c->gprs[ARM_LR]);
					++hits;
				}
				core->step(core);
			}
			fclose(f);
			printf("OK %ld\n", hits);
		}
		else if (!strcmp(cmd, "watch")) {
			struct ARMCore* c = core->cpu;
			wlo = strtoul(a1, 0, 16); whi = strtoul(a2, 0, 16);
			if (!o8) { o8 = c->memory.store8; o16 = c->memory.store16; o32 = c->memory.store32; oMul = c->memory.storeMultiple;
				c->memory.store8 = w8; c->memory.store16 = w16; c->memory.store32 = w32; c->memory.storeMultiple = wMul; }
			if (!wtmp) wtmp = tmpfile();
			puts("OK");
		}
		else if (!strcmp(cmd, "wlog")) {
			FILE* f = fopen(a1, "w"); int ch;
			if (wtmp) { rewind(wtmp); while ((ch = fgetc(wtmp)) != EOF) fputc(ch, f); fclose(wtmp); wtmp = tmpfile(); }
			fclose(f); puts("OK");
		}
		else if (!strcmp(cmd, "rwatch")) {
			struct ARMCore* c = core->cpu;
			FILE* f = fopen(a1, "r");
			if (!f) { puts("ERR file"); continue; }
			if (!rbits) rbits = calloc(0x2000000 / 8, 1);
			memset(rbits, 0, 0x2000000 / 8);
			unsigned lo, hi; long nb = 0;
			while (fscanf(f, "%x %x", &lo, &hi) == 2) {
				for (uint32_t x = lo & 0x01FFFFFF; x < (hi & 0x01FFFFFF) || (hi & 0x01FFFFFF) == 0 && x < 0x2000000; ++x) { rbits[x >> 3] |= 1 << (x & 7); ++nb; }
			}
			fclose(f);
			if (!l8) { l8 = c->memory.load8; l16 = c->memory.load16; l32 = c->memory.load32; lMul = c->memory.loadMultiple;
				c->memory.load8 = r8f; c->memory.load16 = r16f; c->memory.load32 = r32f; c->memory.loadMultiple = rMul; }
			if (!rtmp) rtmp = tmpfile();
			printf("OK %ld\n", nb);
		}
		else if (!strcmp(cmd, "rlog")) {
			FILE* f = fopen(a1, "w"); int ch;
			if (rtmp) { rewind(rtmp); while ((ch = fgetc(rtmp)) != EOF) fputc(ch, f); fclose(rtmp); rtmp = tmpfile(); }
			fclose(f); printf("OK %ld\n", rcount); rcount = 0;
		}
		else if (!strcmp(cmd, "frame")) printf("OK %lu\n", frames);
		else puts("ERR cmd");
	}
	if (core) core->deinit(core);
	return 0;
}
