extern void WLCardGateInit(void);

__attribute__((constructor))
static void WLCardGateCtor(void) {
    WLCardGateInit();
}
