typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
extern u32 GetBoxMonData(void *m, int f, void *d);
u32 foo(void *m){ return GetBoxMonData(m, 11, 0) + 1; }
